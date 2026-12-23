# GUI架构设计

<cite>
**本文引用的文件**   
- [main_window.py](file://gui/qtpy/version2/gallery/app/view/main_window.py)
- [signal_bus.py](file://gui/qtpy/version2/gallery/app/common/signal_bus.py)
- [style_sheet.py](file://gui/qtpy/version2/gallery/app/common/style_sheet.py)
- [title_bar.py](file://gui/qtpy/version2/gallery/app/view/title_bar.py)
- [avatar_widget.py](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py)
- [link_card.py](file://gui/qtpy/version2/gallery/app/components/link_card.py)
- [sample_card.py](file://gui/qtpy/version2/gallery/app/components/sample_card.py)
- [home_interface.py](file://gui/qtpy/version2/gallery/app/view/home_interface.py)
- [gallery_interface.py](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py)
- [config.py](file://gui/qtpy/version2/gallery/app/common/config.py)
- [translator.py](file://gui/qtpy/version2/gallery/app/common/translator.py)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能与可维护性](#性能与可维护性)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)

## 引言
本文件面向基于PyQt5/PyQt6的桌面应用GUI架构，聚焦以下目标：
- 主窗口MainWindow类的继承结构与职责
- FramelessWindow无框窗口实现与自定义标题栏
- NavigationInterface导航系统的设计与交互流程
- 信号槽机制signalBus的工作原理与跨组件通信模式
- 界面分层架构（视图层、组件层、公共模块）的职责划分
- 窗口生命周期管理、布局管理系统、主题样式系统的技术实现细节

该文档以仓库中“gui/qtpy/version2/gallery”为分析范围，结合源码进行系统化说明。

## 项目结构
本项目采用清晰的三层组织方式：
- 视图层（view）：承载页面级界面与业务入口，如主窗口、首页、画廊页等
- 组件层（components）：可复用的UI控件，如头像、链接卡片、示例卡片等
- 公共模块（common）：全局配置、样式表、国际化、图标、信号总线等横切关注点

```mermaid
graph TB
subgraph "视图层"
MW["MainWindow<br/>主窗口"]
HI["HomeInterface<br/>首页"]
GI["GalleryInterface<br/>画廊页"]
TB["CustomTitleBar<br/>自定义标题栏"]
end
subgraph "组件层"
SCV["SampleCardView<br/>示例卡片容器"]
SC["SampleCard<br/>示例卡片"]
LCV["LinkCardView<br/>链接卡片容器"]
LC["LinkCard<br/>链接卡片"]
AW["AvatarWidget<br/>头像组件"]
end
subgraph "公共模块"
SB["SignalBus<br/>信号总线"]
SS["StyleSheet<br/>样式表枚举"]
CFG["Config<br/>应用配置"]
TR["Translator<br/>翻译文本"]
end
MW --> HI
MW --> GI
MW --> TB
HI --> SCV
HI --> LCV
GI --> SC
GI --> LC
MW --> AW
SCV --> SB
LCV --> SS
GI --> SS
MW --> SS
MW --> SB
MW --> CFG
HI --> CFG
GI --> CFG
MW --> TR
```

图表来源
- [main_window.py:66-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L212)
- [home_interface.py:89-326](file://gui/qtpy/version2/gallery/app/view/home_interface.py#L89-L326)
- [gallery_interface.py:150-196](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L150-L196)
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [sample_card.py:10-75](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L10-L75)
- [link_card.py:10-71](file://gui/qtpy/version2/gallery/app/components/link_card.py#L10-L71)
- [avatar_widget.py:7-42](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L7-L42)
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)
- [config.py:19-52](file://gui/qtpy/version2/gallery/app/common/config.py#L19-L52)
- [translator.py:5-19](file://gui/qtpy/version2/gallery/app/common/translator.py#L5-L19)

章节来源
- [main_window.py:66-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L212)
- [home_interface.py:89-326](file://gui/qtpy/version2/gallery/app/view/home_interface.py#L89-L326)
- [gallery_interface.py:150-196](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L150-L196)
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [sample_card.py:10-75](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L10-L75)
- [link_card.py:10-71](file://gui/qtpy/version2/gallery/app/components/link_card.py#L10-L71)
- [avatar_widget.py:7-42](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L7-L42)
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)
- [config.py:19-52](file://gui/qtpy/version2/gallery/app/common/config.py#L19-L52)
- [translator.py:5-19](file://gui/qtpy/version2/gallery/app/common/translator.py#L5-L19)

## 核心组件
- MainWindow：应用主窗口，负责窗口初始化、布局装配、导航项注册、页面切换、事件处理与主题样式加载
- StackedWidget：封装PopUpAniStackedWidget，提供带动画的页面切换能力，并对外暴露currentWidgetChanged信号
- CustomTitleBar：继承自FramelessWindow的TitleBar，扩展图标与标题显示，响应窗口标题与图标变化
- NavigationInterface：来自qfluentwidgets的导航控件，用于左侧菜单与子页面路由
- SignalBus：全局单例信号总线，解耦组件间通信
- StyleSheet：样式表枚举，按主题自动选择QSS资源路径
- Config：应用配置中心，集中管理DPI缩放、语言、材料参数等
- Translator：多语言文本占位与翻译键值

章节来源
- [main_window.py:34-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L34-L212)
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)
- [config.py:19-52](file://gui/qtpy/version2/gallery/app/common/config.py#L19-L52)
- [translator.py:5-19](file://gui/qtpy/version2/gallery/app/common/translator.py#L5-L19)

## 架构总览
整体架构遵循“视图层-组件层-公共模块”的分层原则，通过信号总线进行松耦合通信，使用样式表枚举统一主题资源，配置中心统一管理应用设置。

```mermaid
classDiagram
class MainWindow {
+initLayout()
+initNavigation()
+addSubInterface(interface, objectName, icon, text, position)
+initWindow()
+switchTo(widget, triggerByUser)
+resizeEvent(e)
+showMessageBox()
+switchToSample(routeKey, index)
}
class StackedWidget {
+currentWidgetChanged
+addWidget(widget)
+setCurrentWidget(widget, popOut)
+setCurrentIndex(index, popOut)
}
class CustomTitleBar {
+setTitle(title)
+setIcon(icon)
}
class SignalBus {
+switchToSampleCard
}
class StyleSheet {
+path(theme)
}
class Config {
+dpiScale
+language
+blurRadius
+checkUpdateAtStartUp
}
MainWindow --> StackedWidget : "组合"
MainWindow --> CustomTitleBar : "组合"
MainWindow --> SignalBus : "订阅/发布"
MainWindow --> StyleSheet : "应用样式"
MainWindow --> Config : "读取配置"
```

图表来源
- [main_window.py:34-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L34-L212)
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)
- [config.py:19-52](file://gui/qtpy/version2/gallery/app/common/config.py#L19-L52)

## 详细组件分析

### 主窗口MainWindow与无框窗口FramelessWindow
- 继承结构：MainWindow继承自FramelessWindow，获得无边框窗口能力；通过setTitleBar注入CustomTitleBar，完成标题栏定制
- 生命周期：
  - __init__：创建布局、实例化各子页面、初始化布局与导航、调用initWindow设置尺寸、图标、标题与居中
  - initLayout：装配左侧导航与右侧内容区，绑定信号（如switchToSampleCard），确保标题栏层级正确
  - initNavigation：注册所有子页面到NavigationInterface，设置默认路由，绑定当前页面变化同步导航选中状态
  - initWindow：设置窗口尺寸、最小宽度、图标、标题、位置，并应用MAIN_WINDOW样式
- 页面切换：
  - switchTo：根据触发来源决定是否使用弹出式动画切换
  - switchToSample：通过findChildren查找目标GalleryInterface并按索引滚动到对应示例卡片
- 事件处理：
  - resizeEvent：动态调整自定义标题栏的位置与尺寸
  - showMessageBox：展示帮助消息框

```mermaid
sequenceDiagram
participant App as "应用启动"
participant MW as "MainWindow"
participant ST as "StackedWidget"
participant NB as "NavigationInterface"
participant SB as "SignalBus"
App->>MW : 构造MainWindow
MW->>MW : initLayout()
MW->>NB : addSubInterface(...) 多次
MW->>MW : initWindow()
MW->>ST : setCurrentIndex(0)
Note over MW,NB : 初始显示首页
SB-->>MW : switchToSampleCard.emit(routeKey, index)
MW->>MW : switchToSample(routeKey, index)
MW->>ST : setCurrentWidget(target)
MW->>target : scrollToCard(index)
```

图表来源
- [main_window.py:66-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L212)
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)

章节来源
- [main_window.py:66-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L212)

### 自定义标题栏CustomTitleBar
- 功能：在FramelessWindow的TitleBar基础上增加应用图标与标题标签
- 行为：监听windowIconChanged与windowTitleChanged，更新内部控件显示
- 集成：由MainWindow在构造时通过setTitleBar注入

```mermaid
flowchart TD
Start(["窗口初始化"]) --> SetTitleBar["MainWindow.setTitleBar(CustomTitleBar)"]
SetTitleBar --> IconLabel["添加图标标签"]
SetTitleBar --> TitleLabel["添加标题标签"]
IconLabel --> ListenIcon["监听 windowIconChanged"]
TitleLabel --> ListenTitle["监听 windowTitleChanged"]
ListenIcon --> UpdateIcon["更新图标Pixmap"]
ListenTitle --> UpdateTitle["更新标题文本"]
```

图表来源
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [main_window.py:66-71](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L71)

章节来源
- [title_bar.py:8-32](file://gui/qtpy/version2/gallery/app/view/title_bar.py#L8-L32)
- [main_window.py:66-71](file://gui/qtpy/version2/gallery/app/view/main_window.py#L66-L71)

### 导航系统NavigationInterface
- 作用：左侧导航菜单，支持顶部/底部固定项与滚动项，支持分隔符与自定义小部件
- 使用方式：
  - addSubInterface：将子页面添加到堆叠容器，并在导航中注册路由项
  - setDefaultRouteKey：启用返回按钮时的默认路由
  - displayModeChanged：当导航显示模式变化时提升标题栏层级
- 交互：点击导航项触发onClick回调，调用MainWindow.switchTo进行页面切换

```mermaid
flowchart TD
A["用户点击导航项"] --> B["NavigationInterface.onClick"]
B --> C["MainWindow.switchTo(widget, triggerByUser=True)"]
C --> D{"是否用户触发?"}
D --> |是| E["StackedWidget.setCurrentWidget(widget, 弹出动画)"]
D --> |否| F["StackedWidget.setCurrentWidget(widget, 普通动画)"]
E --> G["同步导航选中状态"]
F --> G
```

图表来源
- [main_window.py:116-163](file://gui/qtpy/version2/gallery/app/view/main_window.py#L116-L163)
- [main_window.py:165-175](file://gui/qtpy/version2/gallery/app/view/main_window.py#L165-L175)
- [main_window.py:190-191](file://gui/qtpy/version2/gallery/app/view/main_window.py#L190-L191)

章节来源
- [main_window.py:116-163](file://gui/qtpy/version2/gallery/app/view/main_window.py#L116-L163)
- [main_window.py:165-175](file://gui/qtpy/version2/gallery/app/view/main_window.py#L165-L175)
- [main_window.py:190-191](file://gui/qtpy/version2/gallery/app/view/main_window.py#L190-L191)

### 信号总线SignalBus与跨组件通信
- 设计：全局单例SignalBus，定义跨组件信号（如switchToSampleCard）
- 使用：
  - 发布者：SampleCard在鼠标释放事件中发射信号，携带routeKey与index
  - 订阅者：MainWindow在initLayout中订阅信号，调用switchToSample执行页面跳转与滚动定位
- 优势：解耦视图与组件，避免直接引用，便于扩展与维护

```mermaid
sequenceDiagram
participant SC as "SampleCard"
participant SB as "SignalBus"
participant MW as "MainWindow"
SC->>SB : emit(switchToSampleCard, routeKey, index)
SB-->>MW : 触发订阅回调
MW->>MW : switchToSample(routeKey, index)
MW->>MW : findChildren(GalleryInterface)
MW->>MW : setCurrentWidget(target)
MW->>target : scrollToCard(index)
```

图表来源
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [sample_card.py:45-47](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L45-L47)
- [main_window.py:110-110](file://gui/qtpy/version2/gallery/app/view/main_window.py#L110-L110)
- [main_window.py:205-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L205-L212)

章节来源
- [signal_bus.py:5-11](file://gui/qtpy/version2/gallery/app/common/signal_bus.py#L5-L11)
- [sample_card.py:45-47](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L45-L47)
- [main_window.py:110-110](file://gui/qtpy/version2/gallery/app/view/main_window.py#L110-L110)
- [main_window.py:205-212](file://gui/qtpy/version2/gallery/app/view/main_window.py#L205-L212)

### 视图层：首页HomeInterface与画廊页GalleryInterface
- HomeInterface：
  - BannerWidget：绘制背景图与圆角路径，叠加链接卡片区域
  - LinkCardView：水平排列多个LinkCard，支持外部链接打开
  - SampleCardView：分组展示示例卡片，每个卡片包含图标、标题、描述，点击后通过SignalBus导航
- GalleryInterface：
  - ToolBar：工具栏包含文档、源码、主题切换、反馈按钮，主题切换通过cfg写入主题模式
  - ExampleCard：示例卡片容器，内嵌具体控件与源码链接
  - scrollToCard：根据索引滚动到指定示例卡片

```mermaid
flowchart TD
H["HomeInterface.loadSamples"] --> S1["BasicInputView.addSampleCard(...)"]
H --> S2["DateTimeView.addSampleCard(...)"]
H --> S3["DialogView.addSampleCard(...)"]
H --> S4["LayoutView.addSampleCard(...)"]
H --> S5["MaterialView.addSampleCard(...)"]
H --> S6["MenuView.addSampleCard(...)"]
H --> S7["ScrollView.addSampleCard(...)"]
H --> S8["StateInfoView.addSampleCard(...)"]
H --> S9["TextView.addSampleCard(...)"]
H --> S10["CollectionView.addSampleCard(...)"]
```

图表来源
- [home_interface.py:114-326](file://gui/qtpy/version2/gallery/app/view/home_interface.py#L114-L326)

章节来源
- [home_interface.py:14-88](file://gui/qtpy/version2/gallery/app/view/home_interface.py#L14-L88)
- [home_interface.py:89-326](file://gui/qtpy/version2/gallery/app/view/home_interface.py#L89-L326)
- [gallery_interface.py:13-72](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L13-L72)
- [gallery_interface.py:74-147](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L74-L147)
- [gallery_interface.py:150-196](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L150-L196)

### 组件层：头像、链接卡片、示例卡片
- AvatarWidget：继承NavigationWidget，绘制圆形头像与名称文本，支持按下/悬停视觉反馈
- LinkCard/LinkCardView：链接卡片容器，点击后通过QDesktopServices.openUrl打开外部链接
- SampleCard/SampleCardView：示例卡片容器，点击后发射SignalBus.switchToSampleCard信号

```mermaid
classDiagram
class AvatarWidget {
+paintEvent(e)
}
class LinkCard {
+mouseReleaseEvent(e)
}
class LinkCardView {
+addCard(icon, title, content, url)
}
class SampleCard {
+mouseReleaseEvent(e)
}
class SampleCardView {
+addSampleCard(icon, title, content, routeKey, index)
}
LinkCardView --> LinkCard : "组合"
SampleCardView --> SampleCard : "组合"
AvatarWidget <|-- NavigationWidget : "继承"
```

图表来源
- [avatar_widget.py:7-42](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L7-L42)
- [link_card.py:10-71](file://gui/qtpy/version2/gallery/app/components/link_card.py#L10-L71)
- [sample_card.py:10-75](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L10-L75)

章节来源
- [avatar_widget.py:7-42](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L7-L42)
- [link_card.py:10-71](file://gui/qtpy/version2/gallery/app/components/link_card.py#L10-L71)
- [sample_card.py:10-75](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L10-L75)

### 公共模块：样式表、配置、翻译
- StyleSheet：枚举样式名，path方法根据Theme.AUTO或指定主题返回QSS资源路径，供各组件apply
- Config：集中管理DPI缩放、语言、材料模糊半径、启动检查更新等配置项，并通过qconfig加载JSON配置文件
- Translator：提供常用翻译键值占位，便于后续接入多语言资源

```mermaid
flowchart TD
A["组件调用 StyleSheet.XXX.apply(self)"] --> B["StyleSheet.path(theme=Theme.AUTO)"]
B --> C["根据 qconfig.theme 选择 light/dark 路径"]
C --> D[":/gallery/qss/{theme}/{name}.qss"]
```

图表来源
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)

章节来源
- [style_sheet.py:7-22](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L7-L22)
- [config.py:19-52](file://gui/qtpy/version2/gallery/app/common/config.py#L19-L52)
- [translator.py:5-19](file://gui/qtpy/version2/gallery/app/common/translator.py#L5-L19)

## 依赖关系分析
- 视图层依赖：
  - MainWindow依赖qfluentwidgets的NavigationInterface、PopUpAniStackedWidget、FluentIcon
  - MainWindow依赖framelesswindow的FramelessWindow与TitleBar
  - 视图层依赖公共模块：signalBus、StyleSheet、cfg、Icon
- 组件层依赖：
  - SampleCard依赖signalBus与StyleSheet
  - LinkCard依赖StyleSheet
  - AvatarWidget依赖qfluentwidgets的NavigationWidget与isDarkTheme
- 公共模块依赖：
  - StyleSheet依赖qfluentwidgets的StyleSheetBase、Theme、isDarkTheme、qconfig
  - Config依赖qfluentwidgets的QConfig、各类Validator与Serializer

```mermaid
graph LR
MW["MainWindow"] --> QFW["qfluentwidgets"]
MW --> FLW["framelesswindow"]
MW --> SB["SignalBus"]
MW --> SS["StyleSheet"]
MW --> CFG["Config"]
SC["SampleCard"] --> SB
SC --> SS
LC["LinkCard"] --> SS
AW["AvatarWidget"] --> QFW
SS --> QFW
CFG --> QFW
```

图表来源
- [main_window.py:1-31](file://gui/qtpy/version2/gallery/app/view/main_window.py#L1-L31)
- [sample_card.py:1-8](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L1-L8)
- [link_card.py:1-8](file://gui/qtpy/version2/gallery/app/components/link_card.py#L1-L8)
- [avatar_widget.py:1-4](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L1-L4)
- [style_sheet.py:1-4](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L1-L4)
- [config.py:1-6](file://gui/qtpy/version2/gallery/app/common/config.py#L1-L6)

章节来源
- [main_window.py:1-31](file://gui/qtpy/version2/gallery/app/view/main_window.py#L1-L31)
- [sample_card.py:1-8](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L1-L8)
- [link_card.py:1-8](file://gui/qtpy/version2/gallery/app/components/link_card.py#L1-L8)
- [avatar_widget.py:1-4](file://gui/qtpy/version2/gallery/app/components/avatar_widget.py#L1-L4)
- [style_sheet.py:1-4](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L1-L4)
- [config.py:1-6](file://gui/qtpy/version2/gallery/app/common/config.py#L1-L6)

## 性能与可维护性
- 动画与渲染：
  - PopUpAniStackedWidget提供页面切换动画，注意频繁切换可能带来重绘开销
  - BannerWidget自定义绘制路径与图片缩放，建议在高分屏下谨慎使用大图
- 布局与滚动：
  - FlowLayout与ScrollArea组合适合大量示例卡片的展示，但需控制卡片数量以避免内存占用过高
- 样式系统：
  - StyleSheet枚举集中管理QSS，便于主题切换与样式复用
- 配置与国际化：
  - Config集中管理应用设置，建议按需加载与缓存
  - Translator预留翻译键值，便于后续接入完整多语言资源

[本节为通用指导，不直接分析具体文件]

## 故障排查指南
- 主题切换无效：
  - 检查ToolButton.toggleTheme是否正确写入cfg.themeMode
  - 确认StyleSheet.path能根据qconfig.theme返回正确的QSS路径
- 导航未高亮或页面未切换：
  - 检查addSubInterface中objectName与setDefaultRouteKey是否一致
  - 确认stackWidget.currentWidgetChanged与navigationInterface.setCurrentItem的绑定
- 信号未触发：
  - 确认SignalBus.switchToSampleCard已在MainWindow.initLayout中connect
  - 检查SampleCard.mouseReleaseEvent是否正确emit信号
- 标题栏错位：
  - 检查MainWindow.resizeEvent中titleBar.move与resize逻辑是否与窗口尺寸匹配

章节来源
- [gallery_interface.py:69-71](file://gui/qtpy/version2/gallery/app/view/gallery_interface.py#L69-L71)
- [style_sheet.py:19-21](file://gui/qtpy/version2/gallery/app/common/style_sheet.py#L19-L21)
- [main_window.py:155-163](file://gui/qtpy/version2/gallery/app/view/main_window.py#L155-L163)
- [main_window.py:110-110](file://gui/qtpy/version2/gallery/app/view/main_window.py#L110-L110)
- [sample_card.py:45-47](file://gui/qtpy/version2/gallery/app/components/sample_card.py#L45-L47)
- [main_window.py:193-195](file://gui/qtpy/version2/gallery/app/view/main_window.py#L193-L195)

## 结论
本GUI架构以MainWindow为核心，结合FramelessWindow与CustomTitleBar实现无框窗口与自定义标题栏；通过NavigationInterface构建清晰的导航体系；借助SignalBus实现组件间的解耦通信；以StyleSheet与Config分别管理主题样式与应用配置。视图层与组件层职责清晰，公共模块提供横切能力，整体具备良好的可扩展性与可维护性。