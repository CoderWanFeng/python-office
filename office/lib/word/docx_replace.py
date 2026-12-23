# -*- coding: UTF-8 -*-
"""Word 文档批量查找替换（保留原有格式）。

适用场景：批量修改合同/报告/通知里的公司名、日期、金额等固定文字。
python-office 目前有文件名替换（replace4filename）和 PDF 水印，但没有修改
Word 正文内容的能力；本方法补上这一块。

与 office.api.word 里各方法的区别：docx2pdf / merge4docx 等依赖本机安装
Microsoft Word 和 poword，本方法只依赖 python-docx，Windows / macOS / Linux
都能用，且不会改动原文件的段落样式与字体。

Author:
    LycheeTang

Project:
    https://www.python-office.com
"""

import os

try:
    from docx import Document
except ImportError:  # pragma: no cover - 仅在未安装 python-docx 时触发
    Document = None

__all__ = ['docx_replace', 'docx_batch_replace']


def _normalize_replacements(old_text, new_text):
    """把替换规则统一成 dict。

    Args:
        old_text (str | dict): 要查找的文字；传 dict 时表示多条规则，此时忽略 new_text。
        new_text (str | None): 替换后的文字。

    Returns:
        dict: 规则字典，键为旧文字，值为新文字。

    Raises:
        TypeError: old_text 既不是 str 也不是 dict。
        ValueError: 规则为空，或存在空字符串的旧文字。
    """
    if isinstance(old_text, dict):
        rules = dict(old_text)
    elif isinstance(old_text, str):
        rules = {old_text: new_text}
    else:
        raise TypeError('old_text 必须是 str 或 dict')
    if not rules:
        raise ValueError('替换规则不能为空')
    for key, value in rules.items():
        if not isinstance(key, str) or not key:
            raise ValueError('要查找的文字不能为空字符串')
        if value is None:
            rules[key] = ''
        elif not isinstance(value, str):
            raise TypeError('替换后的文字必须是 str')
    return rules


def _require_docx():
    """确认 python-docx 已安装。

    Raises:
        ImportError: 未安装 python-docx。
    """
    if Document is None:
        raise ImportError(
            'Word 内容替换依赖 python-docx，请先执行：pip install python-docx'
        )


def _replace_in_paragraph(paragraph, old_text, new_text):
    """在单个段落内做替换，尽量保留第一个命中 run 的格式。

    Word 会把一段文字拆成多个 run（改一次字体就会多一个 run），
    所以待查找的文字可能横跨多个 run。这里按字符区间定位命中的 run，
    把新文字写进第一个命中的 run，清空中间被完整覆盖的 run，
    最后一个 run 只保留命中区间之后的部分。

    Args:
        paragraph: python-docx 的 Paragraph 对象。
        old_text (str): 要查找的文字，非空。
        new_text (str): 替换后的文字。

    Returns:
        int: 本段落内完成的替换次数。
    """
    replaced = 0
    search_from = 0
    while True:
        runs = paragraph.runs
        if not runs:
            return replaced
        texts = [run.text for run in runs]
        full_text = ''.join(texts)
        start = full_text.find(old_text, search_from)
        if start == -1:
            return replaced
        end = start + len(old_text)

        spans = []
        cursor = 0
        for text in texts:
            spans.append((cursor, cursor + len(text)))
            cursor += len(text)

        hit_indexes = [
            index for index, (run_start, run_end) in enumerate(spans)
            if run_start < end and run_end > start
        ]
        first = hit_indexes[0]
        last = hit_indexes[-1]

        first_start, first_end = spans[first]
        head = texts[first][:start - first_start]
        if first == last:
            tail = texts[first][end - first_start:]
            runs[first].text = head + new_text + tail
        else:
            runs[first].text = head + new_text
            for index in hit_indexes[1:-1]:
                runs[index].text = ''
            last_start, last_end = spans[last]
            runs[last].text = texts[last][end - last_start:]

        replaced += 1
        search_from = start + len(new_text)


def _replace_in_container(container, rules):
    """在段落容器（Document / _Cell / header / footer）内执行替换。

    Args:
        container: 具有 paragraphs 和 tables 属性的对象。
        rules (dict): 替换规则。

    Returns:
        int: 完成的替换次数。
    """
    replaced = 0
    for paragraph in container.paragraphs:
        for old_text, new_text in rules.items():
            replaced += _replace_in_paragraph(paragraph, old_text, new_text)
    for table in container.tables:
        seen_cells = set()
        for row in table.rows:
            for cell in row.cells:
                # 合并单元格在 row.cells 中会重复出现并指向同一个底层 _tc 元素，
                # 去重避免同一单元格被重复替换和重复计数。
                if cell._tc in seen_cells:
                    continue
                seen_cells.add(cell._tc)
                replaced += _replace_in_container(cell, rules)
    return replaced


def _replace_in_document(document, rules, include_headers=True, include_footers=True):
    """在一个已打开的 Document 对象里执行全部替换。

    Args:
        document: python-docx 的 Document 对象。
        rules (dict): 替换规则。
        include_headers (bool): 是否替换页眉。
        include_footers (bool): 是否替换页脚。

    Returns:
        int: 完成的替换次数。
    """
    replaced = _replace_in_container(document, rules)
    seen_elements = set()
    for section in document.sections:
        containers = []
        if include_headers:
            containers.extend((
                section.header,
                section.first_page_header,
                section.even_page_header,
            ))
        if include_footers:
            containers.extend((
                section.footer,
                section.first_page_footer,
                section.even_page_footer,
            ))
        for container in containers:
            # 继承自上一节（或未定义）的页眉/页脚直接跳过，并按底层 XML 元素去重，
            # 避免多节共用页眉/页脚时被重复替换和重复计数。
            if container.is_linked_to_previous:
                continue
            if container._element in seen_elements:
                continue
            seen_elements.add(container._element)
            replaced += _replace_in_container(container, rules)
    return replaced


def docx_replace(
    input_file: str,
    old_text,
    new_text=None,
    output_file: str = None,
    include_headers: bool = True,
    include_footers: bool = True,
) -> int:
    """在单个 Word 文档中查找并替换文字，保留原有格式。

    Args:
        input_file (str): 输入 .docx 文件路径。
        old_text (str | dict): 要查找的文字；传入 dict 时表示多条规则，
            例如 {'旧公司名': '新公司名', '2025年': '2026年'}，此时忽略 new_text。
        new_text (str, optional): 替换后的文字，传空字符串表示删除。默认 None。
        output_file (str, optional): 输出文件路径。默认 None，表示直接修改原文件；
            指定后原文件保持不变，结果另存到该路径。
        include_headers (bool, optional): 是否替换页眉中的文字。默认 True。
        include_footers (bool, optional): 是否替换页脚中的文字。默认 True。

    Returns:
        int: 完成的替换次数（页眉页脚被多个节共用时只计一次）。

    Raises:
        FileNotFoundError: 输入文件不存在。
        ValueError: 文件不是 .docx，或替换规则不合法。
        ImportError: 未安装 python-docx。
    """
    _require_docx()
    rules = _normalize_replacements(old_text, new_text)
    if not os.path.isfile(input_file):
        raise FileNotFoundError('找不到 Word 文件：{}'.format(input_file))
    if not input_file.lower().endswith('.docx'):
        raise ValueError('只支持 .docx 文件，.doc 请先用 doc2docx 转换')

    document = Document(input_file)
    replaced = _replace_in_document(
        document, rules,
        include_headers=include_headers,
        include_footers=include_footers,
    )
    target = output_file or input_file
    parent = os.path.dirname(os.path.abspath(target))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    document.save(target)
    return replaced


def docx_batch_replace(
    input_path: str,
    old_text,
    new_text=None,
    output_dir: str = None,
    recursive: bool = True,
    include_headers: bool = True,
    include_footers: bool = True,
) -> dict:
    """批量替换文件夹里所有 Word 文档的文字。

    Args:
        input_path (str): 输入文件夹路径，也可以传单个 .docx 文件路径。
        old_text (str | dict): 要查找的文字，或由「旧文字: 新文字」组成的规则字典。
        new_text (str, optional): 替换后的文字。old_text 为 dict 时忽略。默认 None。
        output_dir (str, optional): 输出文件夹。默认 None，表示直接修改原文件；
            指定后原文件保持不变，结果按原有目录结构另存到该文件夹。
        recursive (bool, optional): 是否递归处理子文件夹。默认 True。
        include_headers (bool, optional): 是否替换页眉中的文字。默认 True。
        include_footers (bool, optional): 是否替换页脚中的文字。默认 True。

    Returns:
        dict: 处理结果，包含以下键：
            - total_files (int): 扫描到的 .docx 文件数。
            - changed_files (int): 发生替换的文件数。
            - total_replacements (int): 替换次数合计。
            - details (list): 每个文件的明细，每项为 dict，含
              input_file、output_file、replacements。

    Raises:
        FileNotFoundError: 输入路径不存在。
        ValueError: 路径下没有 .docx 文件，或替换规则不合法。
        ImportError: 未安装 python-docx。
    """
    _require_docx()
    rules = _normalize_replacements(old_text, new_text)
    if not os.path.exists(input_path):
        raise FileNotFoundError('找不到路径：{}'.format(input_path))

    files = []
    if os.path.isfile(input_path):
        files.append(input_path)
    else:
        for root, dirs, names in os.walk(input_path):
            dirs.sort()
            for name in sorted(names):
                if name.lower().endswith('.docx') and not name.startswith('~$'):
                    files.append(os.path.join(root, name))
            if not recursive:
                break
    if not files:
        raise ValueError('路径下没有找到 .docx 文件：{}'.format(input_path))

    base = input_path if os.path.isdir(input_path) else os.path.dirname(input_path)
    details = []
    total_replacements = 0
    changed_files = 0
    for file_path in files:
        target = None
        if output_dir:
            relative = os.path.relpath(file_path, base)
            target = os.path.join(output_dir, relative)
        replaced = docx_replace(
            file_path, rules,
            output_file=target,
            include_headers=include_headers,
            include_footers=include_footers,
        )
        total_replacements += replaced
        if replaced:
            changed_files += 1
        details.append({
            'input_file': file_path,
            'output_file': target or file_path,
            'replacements': replaced,
        })

    return {
        'total_files': len(files),
        'changed_files': changed_files,
        'total_replacements': total_replacements,
        'details': details,
    }


def _main(argv=None):
    """命令行入口：python docx_replace.py 文件夹 旧文字 新文字 [输出文件夹]。

    Args:
        argv (list, optional): 命令行参数，默认取 sys.argv[1:]。

    Returns:
        int: 进程退出码，0 表示成功。
    """
    import argparse

    parser = argparse.ArgumentParser(description='批量替换 Word 文档中的文字')
    parser.add_argument('input_path', help='输入文件夹或 .docx 文件')
    parser.add_argument('old_text', help='要查找的文字')
    parser.add_argument('new_text', help='替换后的文字，传空字符串表示删除')
    parser.add_argument('--output-dir', default=None, help='输出文件夹，不传则直接修改原文件')
    parser.add_argument('--no-recursive', action='store_true', help='不处理子文件夹')
    args = parser.parse_args(argv)

    result = docx_batch_replace(
        args.input_path,
        args.old_text,
        args.new_text,
        output_dir=args.output_dir,
        recursive=not args.no_recursive,
    )
    print(
        '扫描 {} 个文件，{} 个文件发生替换，共替换 {} 处'.format(
            result['total_files'], result['changed_files'], result['total_replacements']
        )
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(_main())
