# AI集成示例

<cite>
**本文引用的文件**   
- [examples/poocr/识别银行卡.py](file://examples/poocr/识别银行卡.py)
- [examples/poocr/通用文字识别.py](file://examples/poocr/通用文字识别.py)
- [office/api/ocr.py](file://office/api/ocr.py)
- [examples/pydatav/数据可视化-文章转图云.py](file://examples/pydatav/数据可视化-文章转图云.py)
- [skills/image/txt2wordcloud/__init__.py](file://skills/image/txt2wordcloud/__init__.py)
- [examples/pofinance/1、单次做T.py](file://examples/pofinance/1、单次做T.py)
- [office/api/finance.py](file://office/api/finance.py)
- [skills/finance/t0/__init__.py](file://skills/finance/t0/__init__.py)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#core-components)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介
本教程面向办公自动化与AI集成的实际场景，围绕以下能力提供端到端示例：
- OCR文字识别：银行卡识别、通用文字识别
- 数据可视化：文章转词云
- 金融计算工具：股票T+0收益计算

通过上述能力，演示如何将OCR、可视化与金融计算整合到文档处理、数据分析与交易决策的自动化流程中，形成“智能文档处理—数据分析—金融计算”的一体化解决方案。

## 项目结构
围绕AI集成的关键代码分布在示例脚本与API层：
- OCR相关：示例脚本调用第三方OCR库；API层封装发票识别导出Excel的能力
- 可视化相关：示例脚本调用pydatav生成词云；Skill层对image模块进行再导出
- 金融计算相关：示例脚本直接调用pofinance；API层实现高精度T+0收益计算；Skill层再次导出t0函数

```mermaid
graph TB
subgraph "示例脚本"
E1["poocr/识别银行卡.py"]
E2["poocr/通用文字识别.py"]
E3["pydatav/数据可视化-文章转图云.py"]
E4["pofinance/1、单次做T.py"]
end
subgraph "API层"
A1["office/api/ocr.py"]
A2["office/api/finance.py"]
end
subgraph "Skill层"
S1["skills/image/txt2wordcloud/__init__.py"]
S2["skills/finance/t0/__init__.py"]
end
E1 --> |"调用第三方OCR"| A1
E2 --> |"调用第三方OCR"| A1
E3 --> |"调用pydatav"| S1
E4 --> |"调用pofinance"| A2
S1 --> |"导出txt2wordcloud"| A2
S2 --> |"导出t0"| A2
```

图表来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

章节来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

## 核心组件
- OCR文字识别
  - 银行卡识别：通过第三方OCR库提供的银行卡识别接口，支持本地图片路径或在线图片URL，返回结构化JSON结果
  - 通用文字识别：通过第三方OCR库提供的通用基础识别接口，同样支持本地或在线图片输入，输出JSON文本内容
  - API封装：提供将增值税发票信息识别并导出为Excel的功能，便于后续数据处理与分析
- 数据可视化（文章转词云）
  - 示例脚本调用pydatav.image.txt2wordcloud，将文本文件转换为词云图片
  - Skill层对image模块的txt2wordcloud进行再导出，便于统一入口调用
- 金融计算工具（T+0收益）
  - 示例脚本调用pofinance.t0，传入买入价、卖出价、数量等参数，输出净收益
  - API层使用Decimal进行高精度计算，内置阶梯手续费与印花税逻辑，确保金额精度

章节来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

## 架构总览
下图展示从示例脚本到API层的调用关系，以及外部依赖（第三方OCR库、pydatav、pofinance）的位置。

```mermaid
sequenceDiagram
participant User as "用户脚本"
participant POOCR as "poocr(第三方)"
participant PYDATAV as "pydatav(第三方)"
participant POFINANCE as "pofinance(第三方)"
participant API_OCR as "office.api.ocr"
participant API_FIN as "office.api.finance"
User->>POOCR : 银行卡/通用OCR识别(img_path/img_url, id, key)
POOCR-->>User : JSON识别结果
User->>PYDATAV : txt2wordcloud(filename, color, result_file)
PYDATAV-->>User : 词云图片
User->>POFINANCE : t0(buy_price, sale_price, shares)
POFINANCE-->>User : 净收益(float)
User->>API_OCR : VatInvoiceOCR2Excel(...)
API_OCR->>POOCR : 内部调用发票识别并导出Excel
User->>API_FIN : t0(...)
API_FIN-->>User : 高精度净收益(float)
```

图表来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)

## 详细组件分析

### OCR文字识别（银行卡识别、通用文字识别）
- 功能要点
  - 银行卡识别：通过第三方OCR库的银行卡识别接口，输入本地图片路径或在线图片URL，返回结构化JSON结果
  - 通用文字识别：通过第三方OCR库的基础识别接口，输入本地图片路径或在线图片URL，返回JSON文本内容
  - API封装：提供将增值税发票信息识别并导出为Excel的能力，便于后续数据处理与分析
- 典型调用流程
  - 设置第三方OCR服务的id与key
  - 调用银行卡识别或通用识别接口，传入图片路径或URL
  - 解析返回的JSON结果，提取所需字段（如卡号、姓名、有效期等）
  - 如需批量处理发票，可调用API层的发票识别导出Excel功能

```mermaid
flowchart TD
Start(["开始"]) --> Config["配置OCR服务ID与密钥"]
Config --> Choose{"选择识别类型"}
Choose --> |银行卡| BankOCR["调用银行卡识别接口<br/>img_path/img_url, id, key"]
Choose --> |通用文字| GenOCR["调用通用识别接口<br/>img_path/img_url, id, key"]
BankOCR --> ParseBank["解析JSON结果<br/>提取关键字段"]
GenOCR --> ParseText["解析JSON结果<br/>提取文本内容"]
ParseBank --> End(["结束"])
ParseText --> End
```

图表来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)

章节来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)

### 数据可视化（文章转词云）
- 功能要点
  - 示例脚本调用pydatav.image.txt2wordcloud，将文本文件转换为词云图片
  - Skill层对image模块的txt2wordcloud进行再导出，便于统一入口调用
- 典型调用流程
  - 准备文本文件路径、颜色主题与输出图片路径
  - 调用txt2wordcloud生成词云图片
  - 将生成的词云图片用于报告、展示或归档

```mermaid
flowchart TD
Start(["开始"]) --> Prepare["准备文本文件、颜色、输出路径"]
Prepare --> Call["调用txt2wordcloud(filename, color, result_file)"]
Call --> Save["保存词云图片"]
Save --> End(["结束"])
```

图表来源
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)

章节来源
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)

### 金融计算工具（T+0收益）
- 功能要点
  - 示例脚本调用pofinance.t0，传入买入价、卖出价、数量等参数，输出净收益
  - API层使用Decimal进行高精度计算，内置阶梯手续费与印花税逻辑，确保金额精度
- 业务逻辑流程
  - 计算买入金额与卖出金额
  - 根据交易金额阈值判断手续费按最低标准还是按比例计算
  - 计算印花税（基于卖出金额）
  - 净收益 = 卖出收入 - 买入成本 - 买入手续费 - 卖出手续费 - 印花税

```mermaid
flowchart TD
Start(["开始"]) --> CalcBuy["计算买入金额<br/>buy_money = buy_price × shares"]
CalcBuy --> CheckBuyFee{"买入金额 ≤ 阈值?"}
CheckBuyFee --> |是| BuyRateMin["买入手续费 = 最低手续费"]
CheckBuyFee --> |否| BuyRateCalc["买入手续费 = 买入金额 × 手续费率"]
BuyRateMin --> CalcSale["计算卖出金额<br/>sale_money = sale_price × shares"]
BuyRateCalc --> CalcSale
CalcSale --> CheckSaleFee{"卖出金额 ≤ 阈值?"}
CheckSaleFee --> |是| SaleRateMin["卖出手续费 = 最低手续费"]
CheckSaleFee --> |否| SaleRateCalc["卖出手续费 = 卖出金额 × 手续费率"]
SaleRateMin --> CalcStamp["计算印花税<br/>stamp_tax = sale_money × 印花税率"]
SaleRateCalc --> CalcStamp
CalcStamp --> Profit["净收益 = 卖出收入 - 买入成本<br/>- 买入手续费 - 卖出手续费 - 印花税"]
Profit --> End(["结束"])
```

图表来源
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)

章节来源
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

## 依赖关系分析
- 外部依赖
  - poocr：OCR识别能力（银行卡、通用文字、发票识别）
  - pydatav：文本转词云可视化
  - pofinance：金融计算（T+0收益）
- 内部模块
  - office.api.ocr：封装发票识别导出Excel
  - office.api.finance：高精度T+0收益计算
  - skills.*：对image与finance模块进行再导出，统一入口

```mermaid
graph TB
External["外部依赖"]
POOCR["poocr"]
PYDATAV["pydatav"]
POFINANCE["pofinance"]
Internal["内部模块"]
API_OCR["office.api.ocr"]
API_FIN["office.api.finance"]
SKILL_IMG["skills.image.txt2wordcloud"]
SKILL_FIN["skills.finance.t0"]
Examples["示例脚本"]
EX_POOCR["poocr示例"]
EX_PYDATAV["pydatav示例"]
EX_POFINANCE["pofinance示例"]
External --> POOCR
External --> PYDATAV
External --> POFINANCE
Examples --> EX_POOCR
Examples --> EX_PYDATAV
Examples --> EX_POFINANCE
EX_POOCR --> POOCR
EX_PYDATAV --> PYDATAV
EX_POFINANCE --> POFINANCE
EX_POOCR --> API_OCR
EX_POFINANCE --> API_FIN
SKILL_IMG --> API_FIN
SKILL_FIN --> API_FIN
```

图表来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

章节来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)
- [skills/image/txt2wordcloud/__init__.py:1-6](file://skills/image/txt2wordcloud/__init__.py#L1-L6)
- [skills/finance/t0/__init__.py:1-6](file://skills/finance/t0/__init__.py#L1-L6)

## 性能考虑
- OCR识别
  - 网络请求延迟：优先使用本地图片路径以减少网络开销；批量识别时建议并发控制与重试机制
  - 图片质量：提高清晰度与对比度有助于提升识别准确率
- 词云生成
  - 文本预处理：合理分词与停用词过滤可减少冗余词汇，提升词云可读性
  - 图像尺寸：根据展示需求调整输出图片分辨率，避免过大导致渲染缓慢
- 金融计算
  - 精度保障：使用Decimal避免浮点误差，尤其在大额交易场景中
  - 费率策略：根据实际券商规则调整手续费率与最低手续费，确保计算贴近真实场景

[本节为通用指导，不直接分析具体文件]

## 故障排除指南
- OCR识别失败
  - 检查id与key是否正确配置
  - 确认图片路径或URL有效且可访问
  - 若返回JSON为空或异常，检查图片格式与清晰度
- 词云生成失败
  - 确认文本文件存在且编码正确
  - 检查输出路径权限与磁盘空间
- 金融计算异常
  - 核对买入价、卖出价、数量是否为正数
  - 检查手续费率与最低手续费是否符合预期
  - 注意印花税仅针对卖出金额计算

章节来源
- [examples/poocr/识别银行卡.py:1-17](file://examples/poocr/识别银行卡.py#L1-L17)
- [examples/poocr/通用文字识别.py:1-16](file://examples/poocr/通用文字识别.py#L1-L16)
- [examples/pydatav/数据可视化-文章转图云.py:1-10](file://examples/pydatav/数据可视化-文章转图云.py#L1-L10)
- [examples/pofinance/1、单次做T.py:1-33](file://examples/pofinance/1、单次做T.py#L1-L33)
- [office/api/ocr.py:1-47](file://office/api/ocr.py#L1-L47)
- [office/api/finance.py:1-54](file://office/api/finance.py#L1-L54)

## 结论
通过将OCR、可视化与金融计算能力集成到办公自动化流程中，可以实现从智能文档处理到数据分析再到金融计算的完整闭环。示例脚本提供了快速上手的入口，API层与Skill层则提供了统一的扩展点与复用能力。建议在项目中结合业务场景，进一步封装批处理、错误恢复与日志记录，以提升整体稳定性与可维护性。