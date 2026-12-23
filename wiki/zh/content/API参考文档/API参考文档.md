# API参考文档

<cite>
**本文引用的文件**   
- [office/api/pdf.py](file://office/api/pdf.py)
- [office/api/excel.py](file://office/api/excel.py)
- [office/api/word.py](file://office/api/word.py)
- [office/api/image.py](file://office/api/image.py)
- [office/api/file.py](file://office/api/file.py)
- [office/api/wechat.py](file://office/api/wechat.py)
- [office/api/email.py](file://office/api/email.py)
- [office/api/finance.py](file://office/api/finance.py)
- [office/api/markdown.py](file://office/api/markdown.py)
- [office/api/ocr.py](file://office/api/ocr.py)
- [office/api/ppt.py](file://office/api/ppt.py)
- [office/api/tools.py](file://office/api/tools.py)
- [office/api/video.py](file://office/api/video.py)
- [office/api/web.py](file://office/api/web.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与使用建议](#性能与使用建议)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录：错误码与异常说明](#附录错误码与异常说明)

## 简介
本参考文档面向Python-Office的公共API，按功能模块组织，覆盖PDF、Excel、Word、图像、文件管理、微信自动化等。每个接口提供函数签名、参数说明、返回值类型、异常处理、注意事项与最佳实践，并给出调用流程图与依赖图，帮助快速上手与排错。

## 项目结构
- 所有对外暴露的API统一位于 office/api 目录下，每个模块对应一个功能域（如 pdf.py、excel.py 等）。
- 多数模块是薄封装层，内部委托给第三方库（popdf、poexcel、poword、poimage、pofile、PyOfficeRobot、wftools、povideo、pomarkdown、poocr、poppt、pospider）实现具体逻辑。
- 部分模块在导入失败时提供友好的 ModuleNotFoundError 提示，明确缺失依赖与环境要求。

```mermaid
graph TB
subgraph "API层"
PDF["pdf.py"]
Excel["excel.py"]
Word["word.py"]
Image["image.py"]
File["file.py"]
WeChat["wechat.py"]
PPT["ppt.py"]
Video["video.py"]
Tools["tools.py"]
Markdown["markdown.py"]
OCR["ocr.py"]
Web["web.py"]
Finance["finance.py"]
Email["email.py"]
end
subgraph "第三方库"
popdf["popdf"]
poexcel["poexcel"]
poword["poword"]
poimage["poimage"]
pofile["pofile"]
PyOfficeRobot["PyOfficeRobot"]
poppt["poppt"]
povideo["povideo"]
wftools["wftools"]
pomarkdown["pomarkdown"]
poocr["poocr"]
pospider["pospider"]
end
PDF --> popdf
Excel --> poexcel
Word --> poword
Image --> poimage
File --> pofile
WeChat --> PyOfficeRobot
PPT --> poppt
Video --> povideo
Tools --> wftools
Markdown --> pomarkdown
OCR --> poocr
Web --> pospider
```

**图示来源** 
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [office/api/image.py:1-207](file://office/api/image.py#L1-L207)
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)
- [office/api/wechat.py:1-145](file://office/api/wechat.py#L1-L145)
- [office/api/ppt.py:1-79](file://office/api/ppt.py#L1-L79)
- [office/api/video.py:1-111](file://office/api/video.py#L1-L111)
- [office/api/tools.py:1-198](file://office/api/tools.py#L1-L198)
- [office/api/markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/web.py:1-36](file://office/api/web.py#L1-L36)

**章节来源**
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [office/api/image.py:1-207](file://office/api/image.py#L1-L207)
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)
- [office/api/wechat.py:1-145](file://office/api/wechat.py#L1-L145)
- [office/api/ppt.py:1-79](file://office/api/ppt.py#L1-L79)
- [office/api/video.py:1-111](file://office/api/video.py#L1-L111)
- [office/api/tools.py:1-198](file://office/api/tools.py#L1-L198)
- [office/api/markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/web.py:1-36](file://office/api/web.py#L1-L36)

## 核心组件
- PDF处理API：格式转换、加密解密、水印、拆分合并、删除页面等。
- Excel处理API：模拟数据、合并/拆分、查询、导出PDF等。
- Word处理API：docx/doc互转、转PDF、合并、提取图片。
- 图像处理API：压缩、加水印/去水印、下载、词云、二维码解码、风格转换等。
- 文件管理API：批量重命名、插入/前后缀、搜索、分组、输出列表到Excel等。
- 微信自动化API：发消息、定时发送、群发、关键词聊天、接收消息、智能聊天。
- 其他工具API：翻译、二维码生成、密码生成、天气、URL转IP、文章生成、网速测试等。
- 视频处理API：视频转音频、音频转文字、视频水印、文本转语音、剪辑拼接等。
- PPT处理API：PPT转PDF/PPT转图片、合并PPT。
- Markdown处理API：Excel转Markdown。
- OCR处理API：增值税发票识别导出Excel。
- 网页交互API：URL转电子书。
- 金融计算API：T+0收益计算。
- 邮件API：当前为注释占位，未启用。

**章节来源**
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [office/api/image.py:1-207](file://office/api/image.py#L1-L207)
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)
- [office/api/wechat.py:1-145](file://office/api/wechat.py#L1-L145)
- [office/api/ppt.py:1-79](file://office/api/ppt.py#L1-L79)
- [office/api/video.py:1-111](file://office/api/video.py#L1-L111)
- [office/api/tools.py:1-198](file://office/api/tools.py#L1-L198)
- [office/api/markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/web.py:1-36](file://office/api/web.py#L1-L36)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [office/api/email.py:1-45](file://office/api/email.py#L1-L45)

## 架构总览
下图展示典型调用链：用户代码调用 office.api.* 中的函数，再由各模块加载第三方库执行实际任务。

```mermaid
sequenceDiagram
participant User as "用户代码"
participant API as "office.api.*"
participant Lib as "第三方库(popdf/poexcel/poword/...)"
participant OS as "操作系统/外部服务"
User->>API : 调用业务API(如 pdf2docx)
API->>Lib : 委托具体实现
Lib->>OS : 读写文件/调用系统能力
OS-->>Lib : 返回结果/状态
Lib-->>API : 返回执行结果
API-->>User : 返回None或具体值
```

**图示来源**
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)
- [office/api/excel.py:39-76](file://office/api/excel.py#L39-L76)
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)
- [office/api/image.py:21-35](file://office/api/image.py#L21-L35)
- [office/api/file.py:44-61](file://office/api/file.py#L44-L61)
- [office/api/wechat.py:32-45](file://office/api/wechat.py#L32-L45)
- [office/api/ppt.py:31-44](file://office/api/ppt.py#L31-L44)
- [office/api/video.py:24-37](file://office/api/video.py#L24-L37)
- [office/api/tools.py:24-37](file://office/api/tools.py#L24-L37)
- [office/api/markdown.py:19-39](file://office/api/markdown.py#L19-L39)
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)
- [office/api/web.py:22-35](file://office/api/web.py#L22-L35)

## 详细组件分析

### PDF处理API
- 主要函数
  - pdf2docx(input_file, output_path=None, file_path=None)
  - pdf2imgs(input_file, output_file=None, merge=False, pdf_path=None, out_dir=None)
  - txt2pdf(input_file, output_file=None)
  - split4pdf(input_file, output_file=None, from_page=-1, to_page=-1)
  - encrypt4pdf(password, input_file=None, output_file=None, input_path=None, output_path=None)
  - decrypt4pdf(password, input_file=None, output_file=None, input_path=None, output_path=None)
  - add_text_watermark(input_file, point=None, text='python-office', output_file=None, fontname='Helvetica', fontsize=12, color=(1,0,0))
  - merge2pdf(input_file_list, output_file=None, one_by_one=None, output=None)
  - del4pdf(input_file, output_file=None, page_nums=None)
  - add_img_water(input_file, mark_file, output_file, pdf_file_in=None, pdf_file_mark=None, pdf_file_out=None)
  - add_watermark(input_file, point=None, text='python-office', output_file=None, fontname='Helvetica', fontsize=12, color=(1,0,0))
  - add_mark(input_file, mark_str, output_path, output_file=None, pdf_file=None, output_file_name=None)
  - add_watermark_by_parameters(input_file, mark_str, output_path, output_file=None, pdf_file=None, output_file_name=None)

- 参数说明与行为要点
  - 多个函数支持新旧参数别名（如 file_path、pdf_path、out_dir、one_by_one、output、pdf_file_in 等），会触发 DeprecationWarning 并自动映射到新参数。
  - 默认输出路径：txt2pdf 默认 'txt2pdf.pdf'；split4pdf 默认 './output_path/split_pdf.pdf'；merge2pdf 默认 './merged.pdf'；add_text_watermark 默认 './pdf_watermark.pdf'。
  - add_watermark 是 add_text_watermark 的旧别名，已弃用。
  - add_mark 与 add_watermark_by_parameters 实现收敛到后者。

- 返回值与异常
  - 大多数函数返回 None，由底层 popdf 完成IO与转换。
  - 输入路径不存在、权限不足、密码错误等将抛出底层库异常（如 FileNotFoundError、ValueError 等）。

- 使用示例与最佳实践
  - 优先使用新参数名（input_file、output_file），避免使用已弃用参数。
  - 批量操作前检查输入路径与输出目录权限。
  - 对敏感PDF进行加密后再分发，必要时添加水印。

```mermaid
flowchart TD
Start(["开始"]) --> CheckParams["校验参数<br/>兼容旧参数并告警"]
CheckParams --> DefaultPath{"是否设置默认输出?"}
DefaultPath --> |是| SetDefault["设置默认输出路径"]
DefaultPath --> |否| CallPopdf["调用 popdf 实现"]
SetDefault --> CallPopdf
CallPopdf --> End(["结束"])
```

**图示来源**
- [office/api/pdf.py:48-88](file://office/api/pdf.py#L48-L88)
- [office/api/pdf.py:90-125](file://office/api/pdf.py#L90-L125)
- [office/api/pdf.py:128-145](file://office/api/pdf.py#L128-L145)
- [office/api/pdf.py:148-168](file://office/api/pdf.py#L148-L168)
- [office/api/pdf.py:171-215](file://office/api/pdf.py#L171-L215)
- [office/api/pdf.py:218-247](file://office/api/pdf.py#L218-L247)
- [office/api/pdf.py:250-288](file://office/api/pdf.py#L250-L288)
- [office/api/pdf.py:291-307](file://office/api/pdf.py#L291-L307)
- [office/api/pdf.py:310-352](file://office/api/pdf.py#L310-L352)
- [office/api/pdf.py:355-382](file://office/api/pdf.py#L355-L382)
- [office/api/pdf.py:387-463](file://office/api/pdf.py#L387-L463)

**章节来源**
- [office/api/pdf.py:48-463](file://office/api/pdf.py#L48-L463)

### Excel处理API
- 主要函数
  - fake2excel(columns=None, rows=1, path='./fake2excel.xlsx', language='zh_CN')
  - merge2excel(dir_path, output_file='merge2excel.xlsx')
  - sheet2excel(file_path, output_path='./')
  - merge2sheet(dir_path, output_sheet_name='Sheet1', output_excel_name='merge2sheet')
  - find_excel_data(search_key, target_dir)
  - split_excel_by_column(filepath, column, worksheet_name=None)
  - excel2pdf(excel_path, pdf_path, sheet_id=0)

- 参数说明与行为要点
  - fake2excel 默认列名为 ['name']，语言支持中文与英文。
  - split_excel_by_column 若 poexcel 未提供该函数，则回退至本地实现。
  - excel2pdf 通过 poexcel.excel2pdf 将指定工作表导出为PDF。

- 返回值与异常
  - 均返回 None。
  - 常见异常：路径不存在、权限不足、Excel损坏等。

- 使用示例与最佳实践
  - 批量合并前先确认目录结构与文件后缀。
  - 拆分大文件时注意内存占用，合理选择工作表。

```mermaid
flowchart TD
S(["开始"]) --> F["fake2excel 生成模拟数据"]
M["merge2excel 合并多文件到不同sheet"]
SP["sheet2excel 拆分为多个文件"]
MS["merge2sheet 合并多sheet到一个sheet"]
FD["find_excel_data 搜索内容"]
SC["split_excel_by_column 按列拆分"]
EP["excel2pdf 导出PDF"]
S --> F --> M --> SP --> MS --> FD --> SC --> EP --> E(["结束"])
```

**图示来源**
- [office/api/excel.py:39-58](file://office/api/excel.py#L39-L58)
- [office/api/excel.py:61-76](file://office/api/excel.py#L61-L76)
- [office/api/excel.py:79-93](file://office/api/excel.py#L79-L93)
- [office/api/excel.py:96-111](file://office/api/excel.py#L96-L111)
- [office/api/excel.py:114-129](file://office/api/excel.py#L114-L129)
- [office/api/excel.py:134-151](file://office/api/excel.py#L134-L151)
- [office/api/excel.py:154-169](file://office/api/excel.py#L154-L169)

**章节来源**
- [office/api/excel.py:39-169](file://office/api/excel.py#L39-L169)

### Word处理API
- 主要函数
  - docx2pdf(path, output_path=None)
  - merge4docx(input_path, output_path, new_word_name='merge4docx')
  - doc2docx(input_path, output_path='./', output_name=None)
  - docx2doc(input_path, output_path='./', output_name=None)
  - docx4imgs(word_path, img_path)

- 参数说明与行为要点
  - 依赖 poword 与 Microsoft Word，仅在Windows环境可用。
  - doc2docx 当 output_path 以 .docx 结尾时，会自动解析父目录与文件名。

- 返回值与异常
  - 返回 None。
  - 缺少 poword 或 Word 时将抛出 ModuleNotFoundError。

- 使用示例与最佳实践
  - 确保安装 poword 且系统已安装Microsoft Word。
  - 批量转换时先创建输出目录。

```mermaid
sequenceDiagram
participant U as "用户"
participant W as "word.py"
participant P as "poword"
U->>W : docx2pdf(path, output_path)
W->>W : _load_poword()
W->>P : docx2pdf(...)
P-->>W : 完成
W-->>U : None
```

**图示来源**
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/word.py:33-48](file://office/api/word.py#L33-L48)

**章节来源**
- [office/api/word.py:20-118](file://office/api/word.py#L20-L118)

### 图像处理API
- 主要函数
  - compress_image(input_file, output_file='./compress_img.jpg', quality=95)
  - image2gif()
  - add_watermark(file, mark, output_path='./', color="#eaeaea", size=30, opacity=0.35, space=200, angle=30)
  - img2Cartoon(path, client_api='', client_secret='')
  - down4img(url, output_path='.', output_name='down4img', type='jpg')
  - txt2wordcloud(filename, color="white", result_file="your_wordcloud.png")
  - pencil4img(input_img, output_path='./', output_name='pencil4img.jpg')
  - decode_qrcode(qrcode_path)
  - del_watermark(input_image, output_image=r'./del_water_mark.jpg')

- 参数说明与行为要点
  - decode_qrcode 使用内置实现，返回字符串（未识别为空串）。
  - 其余函数委托 poimage 实现。

- 返回值与异常
  - 除 decode_qrcode 返回 str 外，其余返回 None。
  - 网络请求失败、图片损坏、路径不可写等将抛异常。

- 使用示例与最佳实践
  - 批量压缩时控制 quality 平衡体积与质量。
  - 水印参数可调颜色、大小、透明度、间距与角度。

```mermaid
flowchart TD
A["compress_image 压缩"]
B["add_watermark 加水印"]
C["del_watermark 去水印"]
D["decode_qrcode 解码二维码"]
E["down4img 下载图片"]
F["txt2wordcloud 词云"]
G["pencil4img 铅笔风格"]
H["img2Cartoon 卡通风格"]
I["image2gif GIF转换"]
A --> B --> C --> D --> E --> F --> G --> H --> I
```

**图示来源**
- [office/api/image.py:21-35](file://office/api/image.py#L21-L35)
- [office/api/image.py:58-78](file://office/api/image.py#L58-L78)
- [office/api/image.py:83-103](file://office/api/image.py#L83-L103)
- [office/api/image.py:107-128](file://office/api/image.py#L107-L128)
- [office/api/image.py:131-145](file://office/api/image.py#L131-L145)
- [office/api/image.py:149-169](file://office/api/image.py#L149-L169)
- [office/api/image.py:173-189](file://office/api/image.py#L173-L189)
- [office/api/image.py:192-205](file://office/api/image.py#L192-L205)

**章节来源**
- [office/api/image.py:21-205](file://office/api/image.py#L21-L205)

### 文件管理API
- 主要函数
  - replace4filename(path, del_content, replace_content='', dir_rename=True, file_rename=True, suffix=None)
  - file_name_insert_content(file_path, insert_position, insert_content)
  - file_name_add_prefix(file_path, prefix_content)
  - file_name_add_postfix(file_path, postfix_content)
  - output_file_list_to_excel(dir_path)
  - add_line_by_type(add_line_dict, file_path, file_type='.py', output_path=r'add_line')
  - search_specify_type_file(file_path, file_type)
  - group_by_name(path, output_path=None, del_old_file=None)
  - get_files(path, name='', suffix=None, sub=False, level=0) -> list

- 参数说明与行为要点
  - replace4filename 支持同时修改文件夹与文件名称，可指定后缀过滤。
  - get_files 返回文件路径列表，支持子目录与层级限制。

- 返回值与异常
  - 除 get_files 返回 list 外，其余返回 None。
  - 常见异常：路径不存在、权限不足、IO错误。

- 使用示例与最佳实践
  - 批量重命名前备份原文件。
  - 搜索与分组时限定后缀减少误匹配。

```mermaid
flowchart TD
R["replace4filename 批量改名"]
I["file_name_insert_content 中间插入"]
P["file_name_add_prefix 加前缀"]
Q["file_name_add_postfix 加后缀"]
O["output_file_list_to_excel 输出列表到Excel"]
S["search_specify_type_file 搜索指定类型"]
G["group_by_name 按名称分组"]
L["get_files 获取文件列表"]
R --> I --> P --> Q --> O --> S --> G --> L
```

**图示来源**
- [office/api/file.py:44-61](file://office/api/file.py#L44-L61)
- [office/api/file.py:65-78](file://office/api/file.py#L65-L78)
- [office/api/file.py:82-94](file://office/api/file.py#L82-L94)
- [office/api/file.py:98-110](file://office/api/file.py#L98-L110)
- [office/api/file.py:113-124](file://office/api/file.py#L113-L124)
- [office/api/file.py:127-144](file://office/api/file.py#L127-L144)
- [office/api/file.py:148-160](file://office/api/file.py#L148-L160)
- [office/api/file.py:163-179](file://office/api/file.py#L163-L179)
- [office/api/file.py:182-197](file://office/api/file.py#L182-L197)

**章节来源**
- [office/api/file.py:44-197](file://office/api/file.py#L44-L197)

### 微信自动化API
- 主要函数
  - send_message(who, message)
  - send_message_by_time(who, message, time)
  - chat_by_keywords(who, keywords)
  - send_file(who, file)
  - group_send()
  - receive_message(who='文件传输助手', txt='userMessage.txt', output_path='./')
  - chat_robot(who='程序员晚枫')

- 参数说明与行为要点
  - 依赖 PyOfficeRobot 与桌面微信，仅Windows可用。
  - receive_message 将收到的消息保存到指定文件。

- 返回值与异常
  - 返回 None。
  - 缺少 PyOfficeRobot 或微信未登录将抛出 ModuleNotFoundError 或运行时异常。

- 使用示例与最佳实践
  - 定时发送需确保程序持续运行。
  - 关键词聊天需配置足够多的触发词。

```mermaid
sequenceDiagram
participant U as "用户"
participant WX as "wechat.py"
participant POR as "PyOfficeRobot"
U->>WX : send_message(who, message)
WX->>POR : chat.send_message(...)
POR-->>WX : 完成
WX-->>U : None
```

**图示来源**
- [office/api/wechat.py:19-29](file://office/api/wechat.py#L19-L29)
- [office/api/wechat.py:32-45](file://office/api/wechat.py#L32-L45)

**章节来源**
- [office/api/wechat.py:19-144](file://office/api/wechat.py#L19-L144)

### PPT处理API
- 主要函数
  - ppt2pdf(path, output_path=r'./')
  - ppt2img(input_path, output_path=r'./', merge=False)
  - merge4ppt(input_path, output_path=r'./', output_name='merge4ppt.pptx')

- 参数说明与行为要点
  - 依赖 poppt 与 Microsoft PowerPoint，仅Windows可用。

- 返回值与异常
  - 返回 None。
  - 缺少 poppt 或PowerPoint将抛出 ModuleNotFoundError。

**章节来源**
- [office/api/ppt.py:18-78](file://office/api/ppt.py#L18-L78)

### 视频处理API
- 主要函数
  - video2mp3(path, mp3_name=None, output_path=r'./')
  - audio2txt(audio_path, appid, secret_id, secret_key)
  - mark2video(video_path, output_path=r'./', output_name=r'mark2video.mp4', mark_str="www.python-office.com", font_size=28, font_type='Arial', font_color='white')
  - txt2mp3(content='程序员晚枫', file=None, mp3=r'./程序员晚枫.mp3', speak=True)
  - 剪辑/拼接/抽音/加音等：cut_video、cut_audio、crop_video、concat_videos、concat_audios、add_audio_to_video（从 office.lib.video.video_edit_service 导入）

- 参数说明与行为要点
  - audio2txt 本地音频不超过5MB。
  - mark2video 水印仅支持英文字符。

- 返回值与异常
  - 返回 None（txt2mp3 返回 povideo.txt2mp3 的结果）。
  - 常见异常：FFmpeg缺失、编码不支持、路径不可写。

**章节来源**
- [office/api/video.py:24-97](file://office/api/video.py#L24-L97)
- [office/api/video.py:100-108](file://office/api/video.py#L100-L108)

### 工具类API
- 主要函数
  - transtools(to_lang, content, from_lang='zh') -> str
  - qrcodetools(url, output=r'./qrcode_img.png')
  - passwordtools(len=8) -> str
  - weather()
  - url2ip(url) -> str
  - lottery8ticket()
  - create_article(theme, line_num=200)
  - pwd4wifi(len_pwd=8, pwd_list=None)
  - net_speed_test()
  - course()

- 参数说明与行为要点
  - 依赖 wftools 库。
  - course 用于打印项目信息与资源链接。

- 返回值与异常
  - transtools、passwordtools、url2ip 返回字符串。
  - 其余返回 None。

**章节来源**
- [office/api/tools.py:24-197](file://office/api/tools.py#L24-L197)

### Markdown处理API
- 主要函数
  - excel2markdown(input_file, output_file=r'./excel2markdown.md', sheet_name=None)

- 参数说明与行为要点
  - 依赖 pomarkdown 库。

- 返回值与异常
  - 返回 None。

**章节来源**
- [office/api/markdown.py:19-39](file://office/api/markdown.py#L19-L39)

### OCR处理API
- 主要函数
  - VatInvoiceOCR2Excel(input_path, output_path=r'./', output_excel='VatInvoiceOCR2Excel.xlsx', img_url=None, id=None, key=None, file_name=False, trans=False)

- 参数说明与行为要点
  - 依赖 poocr 库，支持百度OCR配置。

- 返回值与异常
  - 返回 None。

**章节来源**
- [office/api/ocr.py:22-45](file://office/api/ocr.py#L22-L45)

### 网页交互API
- 主要函数
  - url2ebook(url, tile)

- 参数说明与行为要点
  - 依赖 pospider 库，需要兼容版本提供 url.url2ebook。

- 返回值与异常
  - 返回 None。

**章节来源**
- [office/api/web.py:22-35](file://office/api/web.py#L22-L35)

### 金融计算API
- 主要函数
  - t0(buy_price, sale_price, shares, w_rate=2.5/10000, min_rate=5, stamp_tax=1/1000) -> float

- 参数说明与行为要点
  - 使用 Decimal 避免浮点精度问题。
  - 手续费按交易金额阈值判断最低收费。

- 返回值与异常
  - 返回做T后的收益金额（float）。

**章节来源**
- [office/api/finance.py:21-49](file://office/api/finance.py#L21-L49)

### 邮件API
- 当前为注释占位，未启用任何公开函数。

**章节来源**
- [office/api/email.py:1-45](file://office/api/email.py#L1-L45)

## 依赖关系分析
- 模块耦合度低，API层仅负责参数校验与默认值处理，核心逻辑下沉至第三方库。
- 关键依赖：
  - PDF: popdf
  - Excel: poexcel
  - Word: poword + Microsoft Word
  - 图像: poimage
  - 文件: pofile
  - 微信: PyOfficeRobot + 桌面微信
  - PPT: poppt + Microsoft PowerPoint
  - 视频: povideo
  - 工具: wftools
  - Markdown: pomarkdown
  - OCR: poocr
  - 网页: pospider

```mermaid
graph LR
PDF["pdf.py"] --> popdf["popdf"]
Excel["excel.py"] --> poexcel["poexcel"]
Word["word.py"] --> poword["poword"]
Image["image.py"] --> poimage["poimage"]
File["file.py"] --> pofile["pofile"]
WeChat["wechat.py"] --> PyOfficeRobot["PyOfficeRobot"]
PPT["ppt.py"] --> poppt["poppt"]
Video["video.py"] --> povideo["povideo"]
Tools["tools.py"] --> wftools["wftools"]
Markdown["markdown.py"] --> pomarkdown["pomarkdown"]
OCR["ocr.py"] --> poocr["poocr"]
Web["web.py"] --> pospider["pospider"]
```

**图示来源**
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [office/api/image.py:1-207](file://office/api/image.py#L1-L207)
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)
- [office/api/wechat.py:1-145](file://office/api/wechat.py#L1-L145)
- [office/api/ppt.py:1-79](file://office/api/ppt.py#L1-L79)
- [office/api/video.py:1-111](file://office/api/video.py#L1-L111)
- [office/api/tools.py:1-198](file://office/api/tools.py#L1-L198)
- [office/api/markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/web.py:1-36](file://office/api/web.py#L1-L36)

**章节来源**
- [office/api/pdf.py:1-464](file://office/api/pdf.py#L1-L464)
- [office/api/excel.py:1-170](file://office/api/excel.py#L1-L170)
- [office/api/word.py:1-119](file://office/api/word.py#L1-L119)
- [office/api/image.py:1-207](file://office/api/image.py#L1-L207)
- [office/api/file.py:1-198](file://office/api/file.py#L1-L198)
- [office/api/wechat.py:1-145](file://office/api/wechat.py#L1-L145)
- [office/api/ppt.py:1-79](file://office/api/ppt.py#L1-L79)
- [office/api/video.py:1-111](file://office/api/video.py#L1-L111)
- [office/api/tools.py:1-198](file://office/api/tools.py#L1-L198)
- [office/api/markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/web.py:1-36](file://office/api/web.py#L1-L36)

## 性能与使用建议
- 批量处理
  - 优先使用批量接口（如 merge2pdf、merge2excel、merge4docx、merge4ppt），减少重复IO。
  - 对大文件拆分/合并时，分批次处理并监控内存占用。
- 路径与权限
  - 提前创建输出目录，避免写入失败。
  - 对只读文件系统或受限账户，谨慎执行批量重命名。
- 依赖与环境
  - Word/PPT相关功能需Windows与Microsoft Office。
  - 微信自动化需桌面微信与PyOfficeRobot。
- 参数优化
  - 图像压缩 quality 控制在70-95之间平衡体积与质量。
  - PDF水印字体与透明度按需调整，避免影响可读性。

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 常见异常类型
  - ModuleNotFoundError：缺少第三方库（poword、poppt、PyOfficeRobot、pospider等）。
  - ImportError：依赖库版本不兼容（如 pospider 不提供 url.url2ebook）。
  - DeprecationWarning：使用了已弃用的参数（如 file_path、pdf_path、one_by_one、output、pdf_file_in 等）。
  - FileNotFoundError/PermissionError：路径不存在或无写入权限。
  - ValueError/OSError：参数非法或底层库执行失败。
- 定位步骤
  - 检查依赖是否安装：pip install 对应库。
  - 检查环境：Windows + Office / 桌面微信。
  - 查看警告信息：替换为新的参数名。
  - 验证路径与权限：确保输入存在、输出可写。
  - 最小化复现：缩小输入范围，逐步定位问题。

**章节来源**
- [office/api/word.py:20-30](file://office/api/word.py#L20-L30)
- [office/api/ppt.py:18-28](file://office/api/ppt.py#L18-L28)
- [office/api/wechat.py:19-29](file://office/api/wechat.py#L19-L29)
- [office/api/web.py:4-19](file://office/api/web.py#L4-L19)
- [office/api/pdf.py:68-88](file://office/api/pdf.py#L68-L88)
- [office/api/pdf.py:107-125](file://office/api/pdf.py#L107-L125)
- [office/api/pdf.py:266-288](file://office/api/pdf.py#L266-L288)
- [office/api/pdf.py:326-352](file://office/api/pdf.py#L326-L352)
- [office/api/pdf.py:403-463](file://office/api/pdf.py#L403-L463)

## 结论
Python-Office的API层提供了统一的入口，屏蔽了底层第三方库的差异，便于快速集成与扩展。建议在项目中优先使用新参数名，关注依赖环境与权限，结合批量接口提升效率。遇到问题时根据“依赖—环境—参数—路径”四步法快速定位。

[本节为总结性内容，不直接分析具体文件]

## 附录：错误码与异常说明
- 依赖缺失
  - ModuleNotFoundError：请安装对应库（poword/poppt/PyOfficeRobot/pospider等）。
- 版本不兼容
  - ImportError：升级或降级依赖库至兼容版本。
- 参数弃用
  - DeprecationWarning：替换为新参数名（如 input_file/output_file/input_file_list）。
- 路径与权限
  - FileNotFoundError/PermissionError：检查路径是否存在与可写。
- 业务异常
  - 底层库可能抛出 ValueError/OSError 等，请捕获并记录日志以便排查。

[本节为通用说明，不直接分析具体文件]