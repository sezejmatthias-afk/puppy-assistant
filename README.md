# 小狗助手 · Puppy Assistant

在 Windows 上用一个聊天窗口处理文档、图表、录音和视频。小狗助手负责组织对话、检索资料和调用工具，模型可以来自 Ollama、本地 GGUF 文件或你自己配置的 API。

**[下载 Windows x64 完整包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1/Puppy-Assistant-5.1-Windows-x64.zip)**　 · 　[单独下载 Word 图文教程](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1/Puppy-Assistant-5.1-Guide-zh-CN.docx)　 · 　[版本说明和校验值](https://github.com/sezejmatthias-afk/puppy-assistant/releases/tag/v5.1)

![小狗助手的聊天首页](assets/desktop.png)

## 第一次使用

1. 下载完整包，在 Windows 中右键选择“全部解压”。打开里面的 Word 教程。
2. 如果用 Ollama，按第 3–6 页从 [Ollama 官网](https://ollama.com/download/windows) 安装桌面版，先确定模型存放位置，再下载 `qwen3.5:4b-mtp-q4_K_M`。
3. 双击解压后的 **小狗助手.exe**，点右上角“模型中心” → “刷新模型”。看到千问 4B 后关闭面板，在输入框发送第一句话。后续在小狗助手里聊天即可。

已有 GGUF 文件时，可用“模型中心” → “高级设置” → “本地文件”登记。使用其他推理程序或云端服务时，选择“本机服务”或“云端 API”。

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

- 面向 Windows x64，程序借助 Edge 或 Chrome 显示界面。教程按 Windows 11、32 GB 内存的联想小新 Pro 14 GT 编写。实际速度取决于模型、硬件和当前负载。
- 完整包提供客户端和七份练习材料。模型权重另行下载。9B、录音转写和向量检索按需添加。录音使用 [Qwen3-ASR 的 Ollama 社区适配版](https://ollama.com/frozenlab/qwen3-asr:0.6b)。
- 使用本地型号时，模型在电脑上运行。使用外部服务前，请核对接收地址、材料和费用。通过外部智能体返回的结果可能进入其云端会话。
- 这是客户端与教程的发布仓库。第三方组件的许可说明随完整包提供。

## 反馈问题

请在 [Issues](https://github.com/sezejmatthias-afk/puppy-assistant/issues) 里写明版本、Windows 版本、模型完整名称、操作步骤和提示文字。公开截图前请遮住密钥、个人路径与私人资料。
