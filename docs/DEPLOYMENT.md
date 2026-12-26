# 本地模型部署资料总目录

[项目首页](../README.md) · [按步骤安装](INSTALL.md) · [源码构建](BUILD.md) · [历史资料发行页](https://github.com/sezejmatthias-afk/puppy-assistant/releases/tag/deployment-archive)

**第一次部署**，选 5.1 完整包即可。**复现旧方案**，按下表找到对应工具包与同版手册。每个归档包内都有文件清单和 SHA-256 校验值。

## 当前版 5.1

| 文件 | 用途 |
| --- | --- |
| [Windows x64 完整包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Windows-x64.zip) | 小狗助手.exe、练习材料、修订版 Word、PDF、校验值与许可 |
| [在线预览](Guide-5.1-zh-CN.pdf) · [下载 PDF](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Guide-zh-CN.pdf) · [下载可编辑 Word](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Guide-zh-CN.docx) | 78 页《从零部署本地模型与使用小狗助手 5.1》 |
| [应用源码](../src/) · [下载源码 ZIP](https://github.com/sezejmatthias-afk/puppy-assistant/archive/refs/tags/v5.1-r1.zip) | Python、HTML、CSS、JavaScript、练习材料、办公模板和开发工具 |
| [CPU 运行组件](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-CPU-Runtime.zip) · [校验清单](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/SHA256SUMS.txt) | 从源码构建用，完整包中已经内置运行组件 |

**按目标查页码**

| 需要完成的事 | 修订版页码 |
| --- | --- |
| 选好保存位置，装 Ollama 与千问 4B，开始聊天 | 3–8 |
| 练习文件、选装 9B 与千问语音、调上下文和自动选模型 | 9–17 |
| 日常写作、压缩对话、查 PDF、Excel 和导出文件 | 18–35 |
| 录音转写、听写、视频与长材料 | 36–45 |
| 项目知识库、长期记忆、备份 | 46–54 |
| 速度、首字等待、模型调度、SSD 缓存和基准测试 | 55–61 |
| 自定义 API、费用、Agent 与 Qoder CN | 62–69 |
| 故障处理与接入已有推理服务 | 70–74 |
| 手动下载、校验、直接运行 GGUF，或交给 Ollama 管理 | 75–78 |

## 历史资料

| 下载 | 原始交付件数 | 内容 |
| --- | ---: | --- |
| [教程与工具包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Local-AI-Deployment-Guides-and-Tools.zip) | 46 | HTML、PDF、原版 Word、练习材料、X7Tools、配置与配套源码 |
| [旧版客户端](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Puppy-3.1-4.0-5.0-Archive.zip) | 7 | 按 3.1、4.0、5.0 分目录，含对应手册 |
| [研究和实测](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Local-AI-Architecture-and-Benchmarks.zip) | 12 | 架构图、模型与缓存研究、逐项测速 CSV、验收与回滚 |
| [校验清单](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/SHA256SUMS.txt) | | 下载后核对三个外层压缩包 |

### 旧版手册怎么配对

- 双模型手动部署有初版、新手详解、零基础演练、从零顺读。选同名配套 ZIP，先看包内的“先读我”。
- 松石绿版与修订版 1.1 各有配套程序。Ollama 官方窗口 2.0、2.1 资料中提供后台工具与 MCP 2.0。
- Windows 实图版 2.2 搭配 X7Tools 2.0。2.3、2.4、2.5 各自搭配文件名注明相应说明书版本的 X7Tools 2.1。
- 2.6–2.9 和 3.0 按文件夹找同一版手册与工具包。3.1、4.0、5.0 见旧版客户端包。5.1 初稿收录在教程包，最新版使用上方修订版。
- 历史工具包含配置环境、拉取模型或登记 Agent 的操作，执行前核对目标路径与版本。历史研究中的目录、服务端口和运行标识使用示例值，测速数据对应报告列出的参考硬件。模型权重按所选方案另行获取。

以下列出 **65 份原始交付件**。每个 ZIP 内另附索引、许可和校验值，嵌套工具包内的文件按一个交付件计数。

### [双模型教程、配置和工具包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Local-AI-Deployment-Guides-and-Tools.zip) · 46 份

- `2.6/小新358H-办公工具包-2.6.zip`
- `2.6/小新358H-本地千问部署与使用-2.6.pdf`
- `2.7/小新358H-办公工具包-2.7.zip`
- `2.7/小新358H-本地千问部署与使用-2.7.pdf`
- `2.8/小新358H-办公工具包-2.8.zip`
- `2.8/小新358H-本地千问部署与使用-2.8.pdf`
- `2.9/小新358H-办公工具包-2.9.zip`
- `2.9/小新358H-本地千问部署与使用-2.9.pdf`
- `3.0/小新358H-本地千问部署与使用-3.0.pdf`
- `3.0/小狗助手-部署工具包-3.0.zip`
- `5.1/小新358H-从零部署模型与小狗助手-5.1.docx`
- `models.ini`
- `小新358H-X7Tools2.0-配套说明2.2.zip`
- `小新358H-X7Tools2.1-配套说明2.3.zip`
- `小新358H-X7Tools2.1-配套说明2.4.zip`
- `小新358H-X7Tools2.1-配套说明2.5.zip`
- `小新358H-七个概念与双模型架构.svg`
- `小新358H-从零部署本地千问-Ollama官方窗口版2.0.pdf`
- `小新358H-从零部署本地千问-Ollama官方窗口版2.1.pdf`
- `小新358H-从零部署本地千问-Windows实图版2.2.pdf`
- `小新358H-从零部署本地千问-Windows实图版2.3.pdf`
- `小新358H-从零部署本地千问-Windows实图版2.4.pdf`
- `小新358H-从零部署本地千问-Windows实图版2.5.pdf`
- `小新358H-从零部署本地千问-松石绿修订版1.1.pdf`
- `小新358H-从零部署本地千问-松石绿版.pdf`
- `小新358H-双模型手册与练习材料-从零顺读版.zip`
- `小新358H-双模型手册与练习材料-零基础演练版.zip`
- `小新358H-双模型手册与配套程序-新手详解版.zip`
- `小新358H-双模型手动部署-从零顺读版.html`
- `小新358H-双模型手动部署-从零顺读版.pdf`
- `小新358H-双模型手动部署-新手详解版.html`
- `小新358H-双模型手动部署-新手详解版.pdf`
- `小新358H-双模型手动部署-零基础演练版.html`
- `小新358H-双模型手动部署-零基础演练版.pdf`
- `小新358H-双模型手动部署.html`
- `小新358H-双模型手动部署.pdf`
- `小新358H-双模型教程与源码.zip`
- `小新358H-后台工具与MCP-官方窗口版2.0.zip`
- `小新358H-本地千问配套工具-松石绿修订版1.1.zip`
- `小新358H-本地千问配套工具-松石绿版.zip`
- `小新助手-松石绿版-首页.png`
- `小新助手-聊天首页.png`
- `本地AI入门与SSD缓存.md`
- `联想358H-Codex全自动部署提示词.txt`
- `部署说明.md`
- `Xiaoxin-358H-config.zip`

### [3.1、4.0、5.0 程序与同期说明书](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Puppy-3.1-4.0-5.0-Archive.zip) · 7 份

- `3.1/小新358H-本地千问部署与使用-3.1.pdf`
- `3.1/小狗助手.exe`
- `4.0/小新358H-从零部署千问与小狗助手-4.0.docx`
- `4.0/小新358H-从零部署千问与小狗助手-4.0.pdf`
- `4.0/小狗助手.exe`
- `5.0/小新358H-从零部署模型与小狗助手-5.0.docx`
- `5.0/小狗助手.exe`

### [架构、缓存研究、测速与开发提示词](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/deployment-archive/Local-AI-Architecture-and-Benchmarks.zip) · 12 份

- `Agent本机调用与实测.md`
- `Codex开发提示词.md`
- `llama.cpp-Agent实测与优化-20261218.md`
- `llama.cpp-Agent逐项测速-20261218.csv`
- `MiniMax-M4专项研究.md`
- `优化架构.svg`
- `办公功能一览.html`
- `办公助手使用图解.html`
- `当前架构.svg`
- `本地推理与科研缓存研究.html`
- `本机优化验收与回滚.md`
- `研究报告.md`
