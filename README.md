# 小狗助手 · Puppy Assistant

**在一个窗口里使用本地模型，处理文档、录音和项目资料。** 小狗助手可以直接读取 GGUF 文件，也可以调用 Ollama、已有的本机服务或自选云端 API。日常在小狗助手里聊天，按需切换模型。

**[下载 Windows x64 完整包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Windows-x64.zip)**　·　[PDF · 78 页](docs/Guide-5.1-zh-CN.pdf)　·　[下载可编辑 Word](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Guide-zh-CN.docx)　·　[全部部署工具与历版教程](docs/DEPLOYMENT.md)

[安装与功能截图](docs/INSTALL.md)　·　[应用源码](src/)　·　[从源码构建](docs/BUILD.md)　·　[更新记录](CHANGELOG.md)　·　[下载与校验](https://github.com/sezejmatthias-afk/puppy-assistant/releases/tag/v5.1-r1)　·　[MIT](LICENSE)

![小狗助手首页，聊天框下方可选自动分配、深入处理和添加附件](assets/desktop.png)

## 第一次打开

1. 下载完整包，右键选 **全部解压**。打开包内的 Word 或 PDF。客户端自带运行环境，界面使用 Edge 或 Chrome。
2. 新电脑从第 3–6 页开始，在 [Ollama](https://ollama.com/download/windows) 选好存放位置，下载 `qwen3.5:4b-mtp-q4_K_M`。已有模型文件可直接看第 75–77 页。
3. 双击 **小狗助手.exe**，在 **模型中心 → 已接入** 刷新模型。看到对应型号后关掉面板，发出第一条消息。基础使用到这里就完成了。

| 你的需求 | 去哪里 |
| --- | --- |
| 直接使用客户端和练习文件 | [完整包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Windows-x64.zip)，内含两种格式的修订版教程 |
| 自己选模型、单独下载 GGUF 或导入 Ollama | [手动部署](docs/INSTALL.md#手动部署本地模型)，第 75–78 页 |
| 找早期双模型配置、X7Tools、旧版程序、缓存研究或测速表 | [按版本查找 65 份归档资料](docs/DEPLOYMENT.md) |
| 读代码、运行自检或打包 | [应用入口](src/dog.py) · [界面](src/ui.js) · [构建工具](tools/) |

## 看看工作界面

| 给不同任务选择模型 | 核对视频画面和原声 |
| --- | --- |
| [![模型中心按任务分配](assets/routes.png)](assets/routes.png) | [![分析关键帧和原声](assets/bothOut.png)](assets/bothOut.png) |
| **查 PDF，回到原文所在页** | **按项目查找资料与来源** |
| [![PDF 页码与回答](assets/pdfOut.png)](assets/pdfOut.png) | [![从项目资料返回出处](assets/kbOut.png)](assets/kbOut.png) |

## 可以做什么

| 功能 | 用法 | 教程 |
| --- | --- | --- |
| 自动或手动选模型 | 日常对话、深入处理、看图、转写可以分别指定型号 | 第 12–17 页 |
| 日常写作 | 划词、粘贴截图、起草邮件和会议纪要，导出 Word | 第 18–23 页 |
| 压缩对话 | 在原对话里发 `/compact`，核对摘要后继续追问 | 第 24 页 |
| 处理办公文件 | 读 Word 和 PPT、定位 PDF 原文、统计 Excel、预览并保存副本 | 第 25–35 页 |
| 音视频 | 千问语音模型单独转写，或搭配文字和视觉模型做纪要、核对视频与字幕 | 第 36–45 页 |
| 项目知识库 | 按项目导入资料、查出处、核对版本、确认长期记忆、备份和恢复 | 第 46–54 页 |
| 资源调度 | 查看负载，切换办公、节电和性能模式，了解上下文与缓存 | 第 55–61 页 |
| 模型和工具扩展 | 接入自选 API，设置费用，允许 Qoder CN 使用 MCP 工具 | 第 62–69 页 |
| 连接排错与手动部署 | 找回模型目录、接入其他本地服务、下载并核对 GGUF 文件 | 第 70–78 页 |

## 运行与数据

- 建议使用 64 位 Windows 和 Edge 或 Chrome。图文教程以 Windows 11、32 GB 内存的小新 Pro 14 GT 为例。先准备一个模型，9B、语音和向量检索按需扩展。
- 程序包内置七份练习材料和本地 CPU 引擎。模型权重单独获取。语音示例采用 [Qwen3-ASR 的 Ollama 社区适配版](https://ollama.com/frozenlab/qwen3-asr:0.6b)。
- 用户数据保存在本机。选择云端服务前核对接收地址、发送内容与用量。外部 Agent 收到的结果可能进入它的云端会话。
- 反馈问题请在 [Issues](https://github.com/sezejmatthias-afk/puppy-assistant/issues) 写明程序版本、系统、模型、复现步骤和报错。公开截图前遮住密钥、个人路径和文件内容。

自有代码采用 [MIT 许可证](LICENSE)。使用、修改及再发布时保留版权声明和许可文本。第三方组件沿用各自许可证，见完整包 `Notices` 与 [引擎许可](src/engine/)。
