# 其他功能API

<cite>
**本文引用的文件**   
- [email.py](file://office/api/email.py)
- [markdown.py](file://office/api/markdown.py)
- [ocr.py](file://office/api/ocr.py)
- [tools.py](file://office/api/tools.py)
- [video.py](file://office/api/video.py)
- [web.py](file://office/api/web.py)
- [finance.py](file://office/api/finance.py)
- [发送邮件.py](file://examples/poemail/发送邮件.py)
- [Excel转Markdown.py](file://examples/pomarkdown/Excel转Markdown.py)
- [通用文字识别.py](file://examples/poocr/通用文字识别.py)
- [工具类功能演示.py](file://examples/potools/工具类功能演示.py)
- [mark2video.py](file://examples/povideo/mark2video.py)
- [网页转电子书.py](file://examples/pospider/网页转电子书.py)
- [1、单次做T.py](file://examples/pofinance/1、单次做T.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与容量限制](#性能与容量限制)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本章节面向“其他功能”模块的API参考，涵盖邮件处理(email)、Markdown处理(markdown)、OCR识别(ocr)、工具类(tools)、视频处理(video)、网页交互(web)、金融计算(finance)等能力。文档将说明各模块的核心函数、参数配置、使用场景、集成方式、第三方服务依赖、配置要求与常见问题排查。

## 项目结构
这些功能以统一的API层暴露，内部多委托给第三方库或本地实现：
- email: 通过 poemail 完成收发（当前示例为占位注释）
- markdown: 通过 pomarkdown.excel2markdown 完成 Excel→Markdown
- ocr: 通过 poocr 提供发票识别等能力
- tools: 通过 wftools 提供翻译、二维码、密码、天气、URL转IP、彩票、文章生成、WiFi密码、网速测试等
- video: 通过 povideo 提供音视频转换、水印、语音转文本、文本转语音；同时导出部分剪辑/拼接能力
- web: 通过 pospider.url.url2ebook 将网页转为电子书
- finance: 纯本地计算，用于股票T+0收益估算

```mermaid
graph TB
subgraph "API层"
A_email["email.py"]
A_markdown["markdown.py"]
A_ocr["ocr.py"]
A_tools["tools.py"]
A_video["video.py"]
A_web["web.py"]
A_finance["finance.py"]
end
subgraph "第三方库"
L_poemail["poemail"]
L_pomarkdown["pomarkdown"]
L_poocr["poocr"]
L_wftools["wftools"]
L_povideo["povideo"]
L_pospider["pospider"]
end
A_email --> L_poemail
A_markdown --> L_pomarkdown
A_ocr --> L_poocr
A_tools --> L_wftools
A_video --> L_povideo
A_web --> L_pospider
```

图表来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [markdown.py:16-39](file://office/api/markdown.py#L16-L39)
- [ocr.py:18-45](file://office/api/ocr.py#L18-L45)
- [tools.py:17-197](file://office/api/tools.py#L17-L197)
- [video.py:17-108](file://office/api/video.py#L17-L108)
- [web.py:4-35](file://office/api/web.py#L4-L35)

章节来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [tools.py:1-198](file://office/api/tools.py#L1-L198)
- [video.py:1-111](file://office/api/video.py#L1-L111)
- [web.py:1-36](file://office/api/web.py#L1-L36)
- [finance.py:1-54](file://office/api/finance.py#L1-L54)

## 核心组件
- 邮件(email): 封装 poemail 的发送/接收接口（当前代码为注释占位，示例脚本展示调用结构）
- Markdown(markdown): excel2markdown(input_file, output_file, sheet_name=None)
- OCR(ocr): VatInvoiceOCR2Excel(...) 支持图片路径/文件夹/在线URL、百度OCR鉴权、输出到Excel
- 工具(tools): transtools、qrcodetools、passwordtools、weather、url2ip、lottery8ticket、create_article、pwd4wifi、net_speed_test、course
- 视频(video): video2mp3、audio2txt、mark2video、txt2mp3；并导出 cut_video/cut_audio/crop_video/concat_videos/concat_audios/add_audio_to_video 等编辑能力
- 网页(web): url2ebook(url, tile)，依赖 pospider
- 金融(finance): t0(buy_price, sale_price, shares, w_rate=..., min_rate=..., stamp_tax=...)

章节来源
- [markdown.py:19-39](file://office/api/markdown.py#L19-L39)
- [ocr.py:22-45](file://office/api/ocr.py#L22-L45)
- [tools.py:24-197](file://office/api/tools.py#L24-L197)
- [video.py:24-108](file://office/api/video.py#L24-L108)
- [web.py:22-35](file://office/api/web.py#L22-L35)
- [finance.py:21-49](file://office/api/finance.py#L21-L49)

## 架构总览
下图展示了从应用侧调用 office.* API 到第三方库的调用链，以及关键的外部依赖与可选能力。

```mermaid
sequenceDiagram
participant App as "应用代码"
participant API as "office.api"
participant Lib as "第三方库"
participant Ext as "外部服务/系统"
App->>API : 调用对应功能函数
alt 邮件
API->>Lib : poemail.send/receive
Lib->>Ext : SMTP服务器
else Markdown
API->>Lib : pomarkdown.excel2markdown
else OCR
API->>Lib : poocr.ocr2excel.VatInvoiceOCR2Excel
Lib->>Ext : 百度OCR服务
else 工具
API->>Lib : wftools.*
else 视频
API->>Lib : povideo.*
else 网页
API->>Lib : pospider.url.url2ebook
else 金融
API->>API : 本地计算(t0)
end
```

图表来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [markdown.py:16-39](file://office/api/markdown.py#L16-L39)
- [ocr.py:18-45](file://office/api/ocr.py#L18-L45)
- [tools.py:17-197](file://office/api/tools.py#L17-L197)
- [video.py:17-108](file://office/api/video.py#L17-L108)
- [web.py:4-35](file://office/api/web.py#L4-L35)
- [finance.py:17-49](file://office/api/finance.py#L17-L49)

## 详细组件分析

### 邮件处理(email)
- 核心函数
  - send_email(key, msg_from, msg_to, msg_cc=None, attach_files=[], msg_subject='', content='', host='qq', port=465)
  - receive_email(key, msg_from, msg_to, output_path='./', status="UNSEEN", msg_subject='', content='', host='qq', port=465)
- 参数说明
  - key: 邮箱授权码/密钥
  - msg_from/msg_to/msg_cc: 发件人/收件人/抄送
  - attach_files: 附件列表
  - msg_subject/content: 主题与正文
  - host/port: SMTP主机与端口
- 使用场景
  - 自动化通知、批量报告邮件发送、定时任务触发
- 集成方法
  - 需安装并配置 poemail，启用SMTP服务并获取授权码
  - 示例见“发送邮件.py”，其中包含占位结构与调用示意
- 第三方依赖
  - poemail
- 配置要求
  - 开启邮箱SMTP服务，获取授权码
- 故障排除
  - 认证失败：检查授权码与host/port是否正确
  - 网络异常：检查防火墙与代理设置
  - 附件过大：拆分文件或压缩后重试

章节来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [发送邮件.py:1-76](file://examples/poemail/发送邮件.py#L1-L76)

### Markdown处理(markdown)
- 核心函数
  - excel2markdown(input_file, output_file='./excel2markdown.md', sheet_name=None)
- 参数说明
  - input_file: 输入Excel路径
  - output_file: 输出Markdown路径
  - sheet_name: 指定工作表名（None表示全部）
- 使用场景
  - 报表数据快速转换为可阅读/可发布的Markdown文档
- 集成方法
  - 直接调用即可，底层由 pomarkdown 完成转换
- 第三方依赖
  - pomarkdown
- 配置要求
  - 无额外配置
- 故障排除
  - 路径不存在：确认input_file存在且可读
  - 权限问题：确保output_file所在目录可写

章节来源
- [markdown.py:19-39](file://office/api/markdown.py#L19-L39)
- [Excel转Markdown.py:1-81](file://examples/pomarkdown/Excel转Markdown.py#L1-L81)

### OCR识别(ocr)
- 核心函数
  - VatInvoiceOCR2Excel(input_path, output_path='./', output_excel='VatInvoiceOCR2Excel.xlsx', img_url=None, id=None, key=None, file_name=False, trans=False)
- 参数说明
  - input_path: 本地图片路径或文件夹路径
  - output_path/output_excel: 输出Excel路径与文件名
  - img_url: 在线图片URL（若提供则优先）
  - id/key: 百度OCR鉴权ID与密钥（也可在配置文件内设置）
  - file_name: 是否用图片文件名作为Sheet名
  - trans: 是否将结果翻译成英文
- 使用场景
  - 增值税发票信息抽取、批量票据归档
- 集成方法
  - 调用 poocr.ocr2excel.VatInvoiceOCR2Excel
- 第三方依赖
  - poocr（百度OCR）
- 配置要求
  - 申请百度OCR ID与Key，或在configPath中配置
- 故障排除
  - 鉴权失败：核对id/key或配置文件
  - 图片不可读：检查路径与格式
  - 网络超时：检查网络连通性与限流策略

章节来源
- [ocr.py:22-45](file://office/api/ocr.py#L22-L45)
- [通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)

### 工具类(tools)
- 核心函数一览
  - transtools(to_lang, content, from_lang='zh') → str
  - qrcodetools(url, output='./qrcode_img.png') → None
  - passwordtools(len=8) → str
  - weather() → None
  - url2ip(url) → str
  - lottery8ticket() → None
  - create_article(theme, line_num=200) → None
  - pwd4wifi(len_pwd=8, pwd_list=None) → None
  - net_speed_test() → None
  - course() → None
- 参数说明
  - 详见各函数签名；常见如to_lang/from_lang、url、len、theme等
- 使用场景
  - 日常办公辅助：翻译、二维码、密码、天气、URL解析、彩票、文章草稿、WiFi密码、网速测试
- 集成方法
  - 直接调用 office.tools.*，底层由 wftools 实现
- 第三方依赖
  - wftools
- 配置要求
  - 多数功能无需配置；天气/网速等可能依赖外部服务
- 故障排除
  - 网络相关：检查DNS/代理/防火墙
  - 外部服务不可用：按错误提示重试或降级

章节来源
- [tools.py:24-197](file://office/api/tools.py#L24-L197)
- [工具类功能演示.py:1-116](file://examples/potools/工具类功能演示.py#L1-L116)

### 视频处理(video)
- 核心函数
  - video2mp3(path, mp3_name=None, output_path='./') → None
  - audio2txt(audio_path, appid, secret_id, secret_key) → None
  - mark2video(video_path, output_path='./', output_name='mark2video.mp4', mark_str='www.python-office.com', font_size=28, font_type='Arial', font_color='white') → None
  - txt2mp3(content='程序员晚枫', file=None, mp3='./程序员晚枫.mp3', speak=True) → None
  - 导出剪辑/拼接能力：cut_video、cut_audio、crop_video、concat_videos、concat_audios、add_audio_to_video
- 参数说明
  - 音频提取：path/mp3_name/output_path
  - 语音转文本：需appid/secret_id/secret_key（腾讯云语音识别）
  - 视频水印：水印内容、字体、字号、颜色等
  - 文本转语音：content/file/mp3/speak
- 使用场景
  - 媒体资产处理：转码、提取音轨、添加水印、语音合成
- 集成方法
  - 调用 povideo.*；剪辑能力从 office.lib.video.video_edit_service 导入
- 第三方依赖
  - povideo；语音识别依赖云服务
- 配置要求
  - 语音识别需配置appid/secret_id/secret_key
- 故障排除
  - 音频转文本失败：检查文件大小（≤5MB）、鉴权与网络
  - 水印渲染异常：检查字体是否存在、字符集是否支持

章节来源
- [video.py:24-108](file://office/api/video.py#L24-L108)
- [mark2video.py:1-29](file://examples/povideo/mark2video.py#L1-L29)

### 网页交互(web)
- 核心函数
  - url2ebook(url, tile) → None
- 参数说明
  - url: 目标网页地址
  - tile: 电子书标题
- 使用场景
  - 将技术文档/博客/教程等网页内容批量转为电子书
- 集成方法
  - 调用 office.web.url2ebook；内部通过 _load_pospider 动态加载 pospider.url.url2ebook
- 第三方依赖
  - pospider（需提供 url.url2ebook）
- 配置要求
  - 安装兼容版本的 pospider
- 故障排除
  - ModuleNotFoundError: 未安装 pospider
  - ImportError: 版本不兼容，缺少 url.url2ebook
  - 网络异常：检查URL可达性与反爬策略

章节来源
- [web.py:4-35](file://office/api/web.py#L4-L35)
- [网页转电子书.py:1-55](file://examples/pospider/网页转电子书.py#L1-L55)

### 金融计算(finance)
- 核心函数
  - t0(buy_price, sale_price, shares, w_rate=2.5/10000, min_rate=5, stamp_tax=1/1000) → float
- 参数说明
  - buy_price/sale_price/shares: 买入价、卖出价、数量
  - w_rate: 佣金费率（默认万0.25）
  - min_rate: 单笔最低手续费（默认5元）
  - stamp_tax: 印花税税率（默认千分之一）
- 使用场景
  - 股票T+0交易收益估算，含佣金与印花税
- 集成方法
  - 直接调用 finance.t0 进行本地计算
- 第三方依赖
  - 无（纯本地计算）
- 配置要求
  - 无
- 故障排除
  - 金额精度：内部使用 Decimal 避免浮点误差
  - 费率调整：根据券商实际费率修改默认参数

章节来源
- [finance.py:21-49](file://office/api/finance.py#L21-L49)
- [1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)

## 依赖关系分析
- 模块耦合
  - API层仅薄封装，主要依赖第三方库，耦合度低、内聚度高
- 外部依赖
  - poemail、pomarkdown、poocr、wftools、povideo、pospider
- 潜在循环依赖
  - 未见循环引用；各模块独立
- 接口契约
  - 对外暴露稳定函数签名，内部实现可替换

```mermaid
graph LR
Email["email.py"] --> POEmail["poemail"]
MD["markdown.py"] --> POMD["pomarkdown"]
OCR["ocr.py"] --> POOCR["poocr"]
Tools["tools.py"] --> WFT["wftools"]
Video["video.py"] --> POV["povideo"]
Web["web.py"] --> POSP["pospider"]
Finance["finance.py"] --> Local["本地计算"]
```

图表来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [markdown.py:16-39](file://office/api/markdown.py#L16-L39)
- [ocr.py:18-45](file://office/api/ocr.py#L18-L45)
- [tools.py:17-197](file://office/api/tools.py#L17-L197)
- [video.py:17-108](file://office/api/video.py#L17-L108)
- [web.py:4-35](file://office/api/web.py#L4-L35)
- [finance.py:17-49](file://office/api/finance.py#L17-L49)

章节来源
- [email.py:1-45](file://office/api/email.py#L1-L45)
- [markdown.py:1-41](file://office/api/markdown.py#L1-L41)
- [ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [tools.py:1-198](file://office/api/tools.py#L1-L198)
- [video.py:1-111](file://office/api/video.py#L1-L111)
- [web.py:1-36](file://office/api/web.py#L1-L36)
- [finance.py:1-54](file://office/api/finance.py#L1-L54)

## 性能与容量限制
- OCR语音转文本
  - 本地音频文件不超过5MB
- 视频处理
  - 大文件转码/加水印耗时较长，建议分批处理与合理并发
- 网页转电子书
  - 长页面/复杂DOM可能影响解析速度，建议分页或精简目标页
- 工具类
  - 网络相关功能受网络质量与第三方服务限流影响

[本节为通用指导，不涉及具体文件分析]

## 故障排除指南
- 邮件发送
  - 现象：认证失败/连接超时
  - 排查：校验授权码、SMTP主机与端口、网络连通性
- Markdown转换
  - 现象：找不到输入文件或写入失败
  - 排查：确认路径存在、权限正确
- OCR识别
  - 现象：鉴权失败/识别为空
  - 排查：核对百度OCR的id/key、图片可读性、网络状态
- 工具类
  - 现象：天气/网速等功能不可用
  - 排查：外部服务可用性、DNS/代理设置
- 视频处理
  - 现象：水印乱码/字体缺失
  - 排查：检查字体文件与字符集；确认输入视频可解码
- 网页转电子书
  - 现象：ModuleNotFoundError/ImportError
  - 排查：安装兼容版本的 pospider，并确保提供 url.url2ebook
- 金融计算
  - 现象：收益异常
  - 排查：核对费率与最低手续费是否符合券商规则

章节来源
- [web.py:4-19](file://office/api/web.py#L4-L19)
- [video.py:39-56](file://office/api/video.py#L39-L56)
- [ocr.py:22-45](file://office/api/ocr.py#L22-L45)
- [tools.py:68-180](file://office/api/tools.py#L68-L180)

## 结论
“其他功能”模块以统一API形式聚合了邮件、Markdown、OCR、工具、视频、网页与金融计算等能力。其设计遵循“薄封装、强解耦”的原则，便于扩展与维护。在实际集成时，请重点关注第三方依赖的安装与配置、网络与鉴权条件，并结合业务场景选择合适的参数与批处理方式以获得最佳性能与稳定性。