# -*- coding: UTF-8 -*-
"""从单个或多个 Word (.docx) 文档中批量提取并汇总表格到 Excel。

适用场景：收集到几十份员工信息登记表、报名表、调研问卷、巡检记录或数据明细表，
手工逐个复制粘贴到 Excel 耗时且容易错位。本方法只依赖 python-docx 与 openpyxl，
跨平台支持 Windows / macOS / Linux，无需安装 Microsoft Word。

三种汇总模式：
    1. ``rows``（列表型表格汇总，未传模板时默认）：
       把单个或多个文档中的数据表按表头对齐合并到同一张 Excel 工作表，
       自动兼容列顺序差异、缺列/多列与表头前的合并标题行。
    2. ``kv``（表单型键值汇总，传入 ``template_file`` 时默认）：
       面向「字段名 | 字段值」结构的 Word 表单，每份文档汇总为 Excel 中的一行；
       支持传入空白模板文档（``template_file``），自动分析空表中的非空标签及
       右侧/下方取值方向，即使填写者增删了表格行，仍能按标签名准确提取。
    3. ``sheets``（分表导出）：
       将提取到的每个 Word 表格写入独立的 Excel 工作表，自动清洗非法工作表名。

与 office.api.excel.excel2word 的关系：excel2word 把 Excel 转为 Word 表格，
本方法负责反向把 Word 表格提取并汇总为 Excel。

Project:
    https://www.python-office.com
"""

import os
import re

from office.exceptions import MissingDependencyError

_VALID_MODES = ('rows', 'kv', 'sheets')
_SHEET_NAME_MAX_LEN = 31
_SHEET_NAME_INVALID_CHARS = re.compile(r'[:\\/?*\[\]]')
_TRAILING_LABEL_PUNCT = re.compile(r'[\s:：]+$')


def _load_deps():
    """按需加载 python-docx 和 openpyxl，缺失时给出明确安装提示。"""
    try:
        from docx import Document
    except ImportError as exc:
        raise MissingDependencyError(
            'Word 表格提取功能依赖 python-docx，请先安装：pip install python-docx'
        ) from exc
    try:
        import openpyxl
        from openpyxl.styles import Font
    except ImportError as exc:
        raise MissingDependencyError(
            'Word 表格汇总导出 Excel 依赖 openpyxl，请先安装：pip install openpyxl'
        ) from exc
    return Document, openpyxl, Font


def word2excel(
    input_path: str,
    output_path: str = './',
    mode: str = None,
    template_file: str = None,
    table_index=None,
    header: bool = True,
    include_source: bool = True,
    recursive: bool = True,
) -> dict:
    """从单个或多个 Word (.docx) 文档提取并汇总表格到 Excel (.xlsx)。

    Args:
        input_path (str): 输入路径，可以是单个 ``.docx`` 文件，也可以是包含多个
            ``.docx`` 文件的文件夹（自动忽略 Word 临时锁文件 ``~$*.docx``）。
        output_path (str, optional): 输出目录或完整的 ``.xlsx`` 文件路径。
            为目录时自动推导文件名；目录不存在时自动创建。默认 ``'./'``。
        mode (str, optional): 汇总模式，可选 ``'rows'``、``'kv'``、``'sheets'``。
            默认 ``None``：传入 ``template_file`` 时自动使用 ``'kv'``，否则使用 ``'rows'``。
        template_file (str, optional): 空白 Word 模板路径（``.docx``），仅在 ``'kv'``
            模式下使用。程序会自动识别模板中的非空字段标签及其对应的右侧或下方填空位，
            按标签匹配读取各已填文档，兼容填写者增删行导致的行列偏移。
        table_index (int | list[int], optional): 仅提取指定序号的表格（从 0 开始），
            可传单个整数或整数列表。默认 ``None`` 表示提取每个文档中的全部表格。
        header (bool, optional): ``'rows'`` 模式下是否把首行视为表头并按列名对齐；
            ``'sheets'`` 模式下是否将首行加粗。默认 ``True``。
        include_source (bool, optional): ``'rows'`` 和 ``'kv'`` 模式下是否在结果表前
            附加来源列（``来源文件``，``'rows'`` 模式同时附带 ``表格序号``）。默认 ``True``。
        recursive (bool, optional): ``input_path`` 为目录时是否递归扫描子目录。默认 ``True``。

    Returns:
        dict: 汇总结果，包含以下键：
            - output_file (str): 生成的 Excel 文件绝对路径。
            - mode (str): 实际使用的汇总模式（``'rows'`` / ``'kv'`` / ``'sheets'``）。
            - files (list[str]): 成功提取到表格的 Word 文件路径列表。
            - skipped_files (list[dict]): 跳过的 Word 文件明细，每项含 ``file`` 和 ``reason``。
            - tables_extracted (int): 实际提取的 Word 表格总数。
            - rows_written (int): 写入 Excel 的数据行总数（不含表头行）。
            - columns (list[str]): 汇总表的列名列表（``'sheets'`` 模式下为空列表）。
            - sheets (list[str]): 生成的 Excel 工作表名称列表。

    Raises:
        FileNotFoundError: ``input_path`` 或 ``template_file`` 不存在。
        ValueError: 参数不合法、输入不是 ``.docx``、目录中找不到 ``.docx`` 文件、
            模板中未识别到字段，或所有文档均未提取到任何表格。
        MissingDependencyError: 未安装 ``python-docx`` 或 ``openpyxl``。
    """
    Document, openpyxl, Font = _load_deps()

    resolved_mode = _resolve_mode(mode, template_file)
    selected_indices = _normalize_table_index(table_index)
    files, base_dir, is_single_file = _collect_docx_files(input_path, recursive)

    template_spec = None
    template_abs = None
    if template_file is not None:
        template_spec = _analyze_template(Document, template_file, selected_indices)
        template_abs = os.path.normcase(os.path.abspath(template_file))

    output_file = _resolve_output_path(input_path, output_path, is_single_file)

    if resolved_mode == 'rows':
        return _export_rows_mode(
            Document, openpyxl, Font, files, base_dir, is_single_file,
            selected_indices, header, include_source, output_file,
        )
    if resolved_mode == 'kv':
        return _export_kv_mode(
            Document, openpyxl, Font, files, base_dir, is_single_file,
            selected_indices, template_spec, template_abs, include_source, output_file,
        )
    return _export_sheets_mode(
        Document, openpyxl, Font, files, base_dir, is_single_file,
        selected_indices, header, output_file,
    )


def _resolve_mode(mode, template_file):
    """校验并确定最终汇总模式。"""
    if mode is None:
        return 'kv' if template_file is not None else 'rows'
    if not isinstance(mode, str) or mode not in _VALID_MODES:
        raise ValueError(
            'mode 只支持 {}，收到：{!r}'.format('、'.join(_VALID_MODES), mode)
        )
    if template_file is not None and mode != 'kv':
        raise ValueError('template_file 仅支持在 kv 模式下使用，当前 mode={!r}'.format(mode))
    return mode


def _normalize_table_index(table_index):
    """把 table_index 规范化为非负整数列表，None 表示全部表格。"""
    if table_index is None:
        return None
    if isinstance(table_index, bool):
        raise ValueError('table_index 必须是非负整数或非负整数列表，收到：{!r}'.format(table_index))
    if isinstance(table_index, int):
        indices = [table_index]
    elif isinstance(table_index, (list, tuple)):
        indices = list(table_index)
    else:
        raise ValueError('table_index 必须是非负整数或非负整数列表，收到：{!r}'.format(table_index))
    if not indices:
        raise ValueError('table_index 不能为空列表')
    normalized = []
    seen = set()
    for idx in indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError('table_index 中的每个序号必须为非负整数，收到：{!r}'.format(idx))
        if idx not in seen:
            seen.add(idx)
            normalized.append(idx)
    return normalized


def _collect_docx_files(input_path, recursive):
    """收集待处理的 .docx 文件列表。"""
    if not os.path.exists(input_path):
        raise FileNotFoundError('找不到路径：{}'.format(input_path))

    if os.path.isfile(input_path):
        if not input_path.lower().endswith('.docx'):
            raise ValueError('仅支持 .docx 文件，收到：{}'.format(input_path))
        return [input_path], os.path.dirname(os.path.abspath(input_path)), True

    files = []
    for root, dirs, names in os.walk(input_path):
        dirs.sort()
        for name in sorted(names):
            if name.lower().endswith('.docx') and not name.startswith('~$'):
                files.append(os.path.join(root, name))
        if not recursive:
            break
    if not files:
        raise ValueError('路径下没有找到 .docx 文件：{}'.format(input_path))
    return files, os.path.abspath(input_path), False


def _resolve_output_path(input_path, output_path, is_single_file):
    """计算输出 .xlsx 路径并创建父目录。"""
    if str(output_path).lower().endswith('.xlsx'):
        target = output_path
    else:
        if is_single_file:
            stem = os.path.splitext(os.path.basename(input_path))[0]
            filename = '{}.xlsx'.format(stem)
        else:
            folder_name = os.path.basename(os.path.abspath(input_path))
            filename = '{}_tables.xlsx'.format(folder_name) if folder_name else 'word2excel.xlsx'
        target = os.path.join(output_path, filename)
    parent = os.path.dirname(os.path.abspath(target))
    if parent:
        os.makedirs(parent, exist_ok=True)
    return os.path.abspath(target)


def _source_label(file_path, base_dir, is_single_file):
    """生成写入来源列的文件标识。"""
    if is_single_file:
        return os.path.basename(file_path)
    return os.path.relpath(os.path.abspath(file_path), base_dir)


def _cell_text(cell) -> str:
    """提取单元格文本，多个非空段落之间以换行符连接。"""
    lines = [p.text.strip() for p in cell.paragraphs if p.text.strip()]
    return '\n'.join(lines)


def _normalize_label(text: str) -> str:
    """规范化表单字段标签：去除首尾空白及末尾中英文冒号。"""
    return _TRAILING_LABEL_PUNCT.sub('', text.strip())


def _select_tables(tables, selected_indices, is_single_file, file_path):
    """按 table_index 选出要处理的表格列表，返回 [(1-based 序号, table), ...]。"""
    if not tables:
        return []
    if selected_indices is None:
        return [(idx + 1, tbl) for idx, tbl in enumerate(tables)]
    chosen = []
    for idx in selected_indices:
        if idx < len(tables):
            chosen.append((idx + 1, tables[idx]))
        elif is_single_file:
            raise ValueError(
                '文件 {} 只有 {} 个表格，无法提取第 {} 个（从 0 开始）'.format(
                    file_path, len(tables), idx
                )
            )
    return chosen


def _build_cell_grid(table):
    """把 python-docx Table 解析成带合并单元格边界信息的网格结构。

    Returns:
        tuple: (grid, boxes)
            - grid: 二维列表，grid[r][c] 为 (tc_element, text)
            - boxes: dict，tc_element -> {'r0', 'c0', 'r1', 'c1', 'text'}
    """
    grid = []
    boxes = {}
    for r_idx, row in enumerate(table.rows):
        row_items = []
        for c_idx, cell in enumerate(row.cells):
            tc = cell._tc
            if tc not in boxes:
                text = _cell_text(cell)
                boxes[tc] = {
                    'r0': r_idx,
                    'c0': c_idx,
                    'r1': r_idx,
                    'c1': c_idx,
                    'text': text,
                }
            else:
                box = boxes[tc]
                if r_idx > box['r1']:
                    box['r1'] = r_idx
                if c_idx > box['c1']:
                    box['c1'] = c_idx
                text = box['text']
            row_items.append((tc, text))
        grid.append(row_items)
    return grid, boxes


def _grid_cell(grid, r, c):
    """安全访问 grid[r][c]，越界返回 None。"""
    if r < 0 or c < 0 or r >= len(grid):
        return None
    if c >= len(grid[r]):
        return None
    return grid[r][c]


def _extract_row_matrix(table):
    """提取列表型表格的二维文本矩阵，跳过全空行，并识别首行通栏标题。

    Returns:
        tuple: (rows, had_banner_skipped)
    """
    grid, _ = _build_cell_grid(table)
    if not grid:
        return []

    start_row = 0
    # 首行如果整行合并为单个单元格（常见于「XX明细表」通栏标题）且下方仍有内容，自动跳过
    if len(grid) >= 2 and len(grid[0]) > 1:
        first_row_tcs = {tc for tc, _ in grid[0]}
        if len(first_row_tcs) == 1:
            start_row = 1

    matrix = []
    for row in grid[start_row:]:
        values = [text for _, text in row]
        if any(val != '' for val in values):
            matrix.append(values)
    return matrix


def _dedupe_headers(raw_header):
    """清洗并去重表头列名。"""
    headers = []
    seen = {}
    for index, cell in enumerate(raw_header):
        name = cell.strip() if cell else ''
        name = name or '列{}'.format(index + 1)
        if name in seen:
            seen[name] += 1
            name = '{}_{}'.format(name, seen[name])
        else:
            seen[name] = 1
        headers.append(name)
    return headers


def _export_rows_mode(
    Document, openpyxl, Font, files, base_dir, is_single_file,
    selected_indices, header, include_source, output_file,
):
    """rows 模式：按表头对齐汇总列表型表格。"""
    processed_files = []
    skipped_files = []
    tables_extracted = 0
    all_columns = []
    seen_columns = set()
    records = []

    for file_path in files:
        doc = Document(file_path)
        chosen = _select_tables(doc.tables, selected_indices, is_single_file, file_path)
        if not chosen:
            skipped_files.append({'file': file_path, 'reason': '未找到可用表格'})
            continue

        file_has_table = False
        source = _source_label(file_path, base_dir, is_single_file)
        for tbl_no, table in chosen:
            matrix = _extract_row_matrix(table)
            if not matrix:
                continue
            file_has_table = True
            tables_extracted += 1

            if header:
                cols = _dedupe_headers(matrix[0])
                data_rows = matrix[1:]
            else:
                width = max(len(r) for r in matrix)
                cols = ['列{}'.format(i + 1) for i in range(width)]
                data_rows = matrix

            for col in cols:
                if col not in seen_columns:
                    seen_columns.add(col)
                    all_columns.append(col)

            for row in data_rows:
                record = {}
                for idx, col in enumerate(cols):
                    record[col] = row[idx] if idx < len(row) else ''
                if include_source:
                    record['_source'] = source
                    record['_table_no'] = tbl_no
                records.append(record)

        if file_has_table:
            processed_files.append(file_path)
        else:
            skipped_files.append({'file': file_path, 'reason': '表格为空'})

    if tables_extracted == 0:
        raise ValueError('未能从输入文档中提取到任何非空表格')

    output_columns = (['来源文件', '表格序号'] + all_columns) if include_source else list(all_columns)
    workbook = openpyxl.Workbook()
    ws = workbook.active
    ws.title = '汇总结果'
    _write_header_row(ws, output_columns, Font)

    for record in records:
        row_values = []
        if include_source:
            row_values.append(record['_source'])
            row_values.append(record['_table_no'])
        for col in all_columns:
            row_values.append(record.get(col, ''))
        ws.append(row_values)

    _autofit_columns(ws)
    workbook.save(output_file)

    return {
        'output_file': output_file,
        'mode': 'rows',
        'files': processed_files,
        'skipped_files': skipped_files,
        'tables_extracted': tables_extracted,
        'rows_written': len(records),
        'columns': output_columns,
        'sheets': [ws.title],
    }


def _analyze_template(Document, template_file, selected_indices):
    """分析空白 Word 模板，提取所有字段标签及取值方向（右侧或下方）。"""
    if not os.path.isfile(template_file):
        raise FileNotFoundError('模板文件不存在：{}'.format(template_file))
    if not template_file.lower().endswith('.docx'):
        raise ValueError('模板文件必须是 .docx 格式，收到：{}'.format(template_file))

    doc = Document(template_file)
    chosen = _select_tables(doc.tables, selected_indices, True, template_file)
    if not chosen:
        raise ValueError('模板文件中没有可用表格：{}'.format(template_file))

    fields = []
    seen_field_names = {}
    all_raw_labels = set()

    for tbl_no, table in chosen:
        grid, boxes = _build_cell_grid(table)
        if not grid:
            continue
        seen_tcs = set()
        for r_idx, row in enumerate(grid):
            row_tcs = {tc for tc, _ in row}
            # 整行合并为一个通栏标题时跳过
            if len(row) > 1 and len(row_tcs) == 1:
                seen_tcs.update(row_tcs)
                continue
            for c_idx, (tc, text) in enumerate(row):
                if tc in seen_tcs:
                    continue
                seen_tcs.add(tc)
                label = _normalize_label(text)
                if not label:
                    continue

                box = boxes[tc]
                right_cell = _grid_cell(grid, box['r0'], box['c1'] + 1)
                down_cell = _grid_cell(grid, box['r1'] + 1, box['c0'])

                direction = None
                if right_cell is not None and right_cell[0] is not tc and right_cell[1] == '':
                    direction = 'right'
                elif down_cell is not None and down_cell[0] is not tc and down_cell[1] == '':
                    direction = 'down'

                if direction is None:
                    continue

                all_raw_labels.add(label)
                if label in seen_field_names:
                    seen_field_names[label] += 1
                    field_name = '{}_{}'.format(label, seen_field_names[label])
                else:
                    seen_field_names[label] = 1
                    field_name = label

                fields.append({
                    'field_name': field_name,
                    'label': label,
                    'occurrence': seen_field_names[label],
                    'direction': direction,
                    'table_no': tbl_no,
                    'r0': box['r0'],
                    'c0': box['c0'],
                    'r1': box['r1'],
                    'c1': box['c1'],
                })

    if not fields:
        raise ValueError(
            '未在模板 {} 中识别到「标签 + 空白填空位」结构，请确认模板为空表'.format(template_file)
        )

    return {'fields': fields, 'known_labels': all_raw_labels}


def _extract_kv_with_template(chosen_tables, template_spec):
    """基于空白模板的字段定义，从已填文档中按标签定位提取字段值。"""
    parsed_tables = []
    for tbl_no, table in chosen_tables:
        grid, boxes = _build_cell_grid(table)
        # 按阅读顺序收集每个归一化标签对应的单元格边界列表，支持同名标签出现多次
        label_matches = {}
        seen_tcs = set()
        for row in grid:
            for tc, text in row:
                if tc in seen_tcs:
                    continue
                seen_tcs.add(tc)
                norm = _normalize_label(text)
                if norm:
                    label_matches.setdefault(norm, []).append((tc, boxes[tc]))
        parsed_tables.append((tbl_no, grid, boxes, label_matches))

    known_labels = template_spec['known_labels']
    record = {}

    for spec in template_spec['fields']:
        label = spec['label']
        occ = spec['occurrence']
        direction = spec['direction']
        value = ''

        # 优先在对应序号的表格中按标签定位，找不到再跨表搜索，兼容增删表格或增删行
        ordered_tables = sorted(
            parsed_tables,
            key=lambda item: (0 if item[0] == spec['table_no'] else 1, item[0]),
        )
        matched = False
        for _tbl_no, grid, _boxes, label_matches in ordered_tables:
            candidates = label_matches.get(label)
            if not candidates or len(candidates) < occ:
                continue
            tc, box = candidates[occ - 1]
            neighbor = (
                _grid_cell(grid, box['r0'], box['c1'] + 1)
                if direction == 'right'
                else _grid_cell(grid, box['r1'] + 1, box['c0'])
            )
            if neighbor is not None and neighbor[0] is not tc:
                candidate_text = neighbor[1]
                if _normalize_label(candidate_text) not in known_labels:
                    value = candidate_text
            matched = True
            break

        # 若填写者误删了标签文字，按原模板坐标兜底
        if not matched:
            for tbl_no, grid, _boxes, _ in parsed_tables:
                if tbl_no != spec['table_no']:
                    continue
                neighbor = (
                    _grid_cell(grid, spec['r0'], spec['c1'] + 1)
                    if direction == 'right'
                    else _grid_cell(grid, spec['r1'] + 1, spec['c0'])
                )
                if neighbor is not None and _normalize_label(neighbor[1]) not in known_labels:
                    value = neighbor[1]
                break

        record[spec['field_name']] = value

    return record


def _extract_kv_auto(chosen_tables):
    """无模板时自动从表单表格识别「键 | 值」对。"""
    record = {}
    seen_keys = {}

    for _tbl_no, table in chosen_tables:
        grid, boxes = _build_cell_grid(table)
        for r_idx, row in enumerate(grid):
            # 取本行按从左到右首次出现的唯一单元格（排除与左侧重复的横向合并，
            # 也排除来自上一行向下延伸的纵向合并分组栏）
            row_cells = []
            seen_in_row = set()
            for tc, text in row:
                if tc in seen_in_row:
                    continue
                seen_in_row.add(tc)
                box = boxes[tc]
                if box['r0'] < r_idx:
                    continue
                row_cells.append((tc, text, box))

            if len(row_cells) < 2:
                continue

            # 若奇数个单元格且首格是跨多行的左侧分组标题（如「基本信息」），跳过首格
            if len(row_cells) % 2 == 1 and row_cells[0][2]['r1'] > row_cells[0][2]['r0']:
                row_cells = row_cells[1:]

            pair_count = len(row_cells) // 2
            for idx in range(pair_count):
                raw_key = row_cells[idx * 2][1]
                val = row_cells[idx * 2 + 1][1]
                key = _normalize_label(raw_key)
                if not key:
                    continue
                if key in seen_keys:
                    seen_keys[key] += 1
                    col_name = '{}_{}'.format(key, seen_keys[key])
                else:
                    seen_keys[key] = 1
                    col_name = key
                record[col_name] = val

    return record


def _export_kv_mode(
    Document, openpyxl, Font, files, base_dir, is_single_file,
    selected_indices, template_spec, template_abs, include_source, output_file,
):
    """kv 模式：表单键值汇总，每份文档生成 Excel 中的一行。"""
    processed_files = []
    skipped_files = []
    tables_extracted = 0
    all_columns = [f['field_name'] for f in template_spec['fields']] if template_spec else []
    seen_columns = set(all_columns)
    records = []

    for file_path in files:
        # 批量扫描目录时，若空白模板也放在同一目录下，自动跳过避免混入空记录
        if (
            not is_single_file
            and template_abs is not None
            and os.path.normcase(os.path.abspath(file_path)) == template_abs
        ):
            skipped_files.append({'file': file_path, 'reason': '与模板文件相同，已跳过'})
            continue

        doc = Document(file_path)
        chosen = _select_tables(doc.tables, selected_indices, is_single_file, file_path)
        if not chosen:
            skipped_files.append({'file': file_path, 'reason': '未找到可用表格'})
            continue

        if template_spec is not None:
            record = _extract_kv_with_template(chosen, template_spec)
        else:
            record = _extract_kv_auto(chosen)

        if not record:
            skipped_files.append({'file': file_path, 'reason': '未识别到有效键值字段'})
            continue

        tables_extracted += len(chosen)
        processed_files.append(file_path)

        for key in record:
            if key not in seen_columns:
                seen_columns.add(key)
                all_columns.append(key)

        if include_source:
            record['_source'] = _source_label(file_path, base_dir, is_single_file)
        records.append(record)

    if not records:
        raise ValueError('未能从输入文档中提取到任何表单数据')

    output_columns = (['来源文件'] + all_columns) if include_source else list(all_columns)
    workbook = openpyxl.Workbook()
    ws = workbook.active
    ws.title = '表单汇总'
    _write_header_row(ws, output_columns, Font)

    for record in records:
        row_values = [record['_source']] if include_source else []
        for col in all_columns:
            row_values.append(record.get(col, ''))
        ws.append(row_values)

    _autofit_columns(ws)
    workbook.save(output_file)

    return {
        'output_file': output_file,
        'mode': 'kv',
        'files': processed_files,
        'skipped_files': skipped_files,
        'tables_extracted': tables_extracted,
        'rows_written': len(records),
        'columns': output_columns,
        'sheets': [ws.title],
    }


def _to_valid_sheet_name(raw_name: str, used_names: set) -> str:
    """生成合法且不重复的 Excel 工作表名（最长 31 字符）。"""
    cleaned = _SHEET_NAME_INVALID_CHARS.sub('_', str(raw_name)).strip()
    base = cleaned[:_SHEET_NAME_MAX_LEN] or 'Sheet'
    candidate = base
    index = 1
    while candidate in used_names:
        suffix = '_{}'.format(index)
        candidate = base[:_SHEET_NAME_MAX_LEN - len(suffix)] + suffix
        index += 1
    used_names.add(candidate)
    return candidate


def _export_sheets_mode(
    Document, openpyxl, Font, files, base_dir, is_single_file,
    selected_indices, header, output_file,
):
    """sheets 模式：把每个 Word 表格导出为独立 Excel 工作表。"""
    processed_files = []
    skipped_files = []
    tables_extracted = 0
    rows_written = 0

    workbook = openpyxl.Workbook()
    default_ws = workbook.active
    used_names = set()
    sheet_names = []

    for file_path in files:
        doc = Document(file_path)
        chosen = _select_tables(doc.tables, selected_indices, is_single_file, file_path)
        if not chosen:
            skipped_files.append({'file': file_path, 'reason': '未找到可用表格'})
            continue

        file_has_table = False
        stem = os.path.splitext(os.path.basename(file_path))[0]
        for tbl_no, table in chosen:
            matrix = _extract_row_matrix(table)
            if not matrix:
                continue
            file_has_table = True
            raw_title = '表{}'.format(tbl_no) if is_single_file else '{}_表{}'.format(stem, tbl_no)
            title = _to_valid_sheet_name(raw_title, used_names)

            if tables_extracted == 0:
                ws = default_ws
                ws.title = title
            else:
                ws = workbook.create_sheet(title)

            if header:
                _write_header_row(ws, matrix[0], Font)
                for row in matrix[1:]:
                    ws.append(row)
                rows_written += max(len(matrix) - 1, 0)
            else:
                for row in matrix:
                    ws.append(row)
                rows_written += len(matrix)

            _autofit_columns(ws)
            sheet_names.append(title)
            tables_extracted += 1

        if file_has_table:
            processed_files.append(file_path)
        else:
            skipped_files.append({'file': file_path, 'reason': '表格为空'})

    if tables_extracted == 0:
        raise ValueError('未能从输入文档中提取到任何非空表格')

    workbook.save(output_file)
    return {
        'output_file': output_file,
        'mode': 'sheets',
        'files': processed_files,
        'skipped_files': skipped_files,
        'tables_extracted': tables_extracted,
        'rows_written': rows_written,
        'columns': [],
        'sheets': sheet_names,
    }


def _write_header_row(ws, headers, Font):
    """写入表头行并加粗。"""
    ws.append(list(headers))
    bold = Font(bold=True)
    for cell in ws[1]:
        cell.font = bold


def _autofit_columns(ws):
    """根据内容长度估算并设置适度的列宽，提升可读性。"""
    for col_cells in ws.columns:
        max_len = 0
        col_letter = col_cells[0].column_letter
        for cell in col_cells:
            text = '' if cell.value is None else str(cell.value)
            width = max(
                (sum(2 if ord(ch) > 127 else 1 for ch in line) for line in text.splitlines()),
                default=0,
            )
            if width > max_len:
                max_len = width
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 10), 50)
