# 小狗助手 5.1 安装与使用

[下载完整包](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Windows-x64.zip) · [图文 PDF](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Guide-zh-CN.pdf) · [可编辑 Word](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Guide-zh-CN.docx) · [部署资料总目录](DEPLOYMENT.md) · [返回首页](../README.md)

## 先准备客户端

在 64 位 Windows 上，下载 **Windows-x64.zip**，右键选择 **全部解压**，将解压目录放在方便日后打开的位置。完整包已经包含小狗助手、内置 CPU 引擎、练习材料和 78 页教程。`CPU-Runtime.zip` 用于从源码构建。模型根据用途单独下载。

可在下载目录的地址栏输入 `powershell` 并回车，执行下方命令，对照 [SHA256SUMS.txt](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/SHA256SUMS.txt) 中同名文件的一行。字母大小写可以忽略。文件校验失败时请重新从发行页下载。

```powershell
Get-FileHash .\Puppy-Assistant-5.1-Windows-x64.zip -Algorithm SHA256
```

## 从 Ollama 下载第一个模型

1. 打开 [Ollama 的 Windows 下载页](https://ollama.com/download/windows)，点 **Download manually**，运行 **OllamaSetup.exe**，点 **Install**。首次使用选择本地运行。具体画面见教程第 3–4 页。
2. 在 **Settings → Model location** 选好模型文件夹。默认目录是 `%USERPROFILE%\.ollama\models`。准备换盘时点 **Browse**，选择文件夹，等到 **Saved** 再返回 **Chat**。
3. 点聊天框下的型号，在 **Find model** 粘贴 `qwen3.5:4b-mtp-q4_K_M`，选择同名行。输入一条消息，点输入框右下角向上箭头。首次发送开始下载，收到回复后让 Ollama 保持运行。
4. 双击 **小狗助手.exe**。看到“今天想聊点什么？”后，在右上角点 **模型中心 → 已接入 → 刷新模型**。看到 4B 和“文字、视觉”后关闭面板。

![仅接入一个千问 4B 时的模型中心](../assets/fresh4.png)

在 **日常** 模式输入要求并发送。对话中的回复上方可查看本次使用的型号。此后在小狗助手继续聊天，管理型号时再打开 Ollama。

![发出第一条通知改写请求后，回复上方显示千问 4B](../assets/realFirst.png)

## 自动选择与手动指定

点击输入框下方的 **自动选择** 可手动固定可对话的型号。到 **模型中心 → 按任务分配** 可分别选择日常、深入处理、图片与视频画面、听写与原声转写的型号，然后点 **保存分配**。只装了 4B 时可先用它处理日常文字和图片。

![模型中心的按任务分配面板](../assets/routes.png)

需要更深入的分析时可在 Ollama 添加 `qwen3.5:9b-q4_K_M`。需要转写时添加 `frozenlab/qwen3-asr:0.6b`，刷新列表后分配给听写与原声转写。语音模型可单独写出原话，做纪要时再调用文字模型整理。第 9–17、36–45 页分别介绍扩展模型和音视频任务。

## 手动部署本地模型

希望自己管理文件时，按第 75–77 页从 [Qwen 官方 GGUF 仓库](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/main) 选择 `Qwen3-4B-Q4_K_M.gguf`，保存到固定目录。此例使用 Qwen3 文字模型。先对照第 76 页的字节数和 SHA-256，再进 **模型中心 → 高级设置 → 本地文件**。

![高级设置分别提供本地文件、本机服务与云端 API](../assets/advanced.png)

填写名称，选择“对话 / 看图”，点 **选择文件**，选中刚核验的 GGUF，点 **登记模型**。在 **已接入** 里找到这条本地文件记录，点右侧 **对话**。内置 CPU 引擎会在请求时读取模型。视觉模型还要在 **选择投影** 中添加配套 mmproj。要将同一文件交给 Ollama 管理，可按第 78 页导入。

![登记成功的本地文件与 Ollama 型号显示在同一列表](../assets/regFile.png)

已有其他本地推理软件时，按第 74 页打开它的服务，选择 **本机服务**，填写接口地址和模型 ID。使用外部服务时，按第 62–67 页进入 **云端 API**，选协议、填地址和自己的凭据，再核对可用型号、费用和发送范围。

## 处理长对话和办公文件

在同一个聊天框里发送 `/compact`，先检查压缩后的摘要，再继续追问。涉及数字、页码或原话时保留源文件，方便随时核查。

![在当前对话输入压缩指令](../assets/compact.png)

处理带文字的 PDF 时在聊天框添加文件，写下要找的内容。上方附件标签和答复一起保留在对话中，便于回到原页。

![按选中页回答 PDF 问题](../assets/pdfOut.png)

进入 **文件加工** 打开 Excel 表，选择公式、区域与函数，先看计算结果，再另存副本。图中 `C2:C3` 求和得到 540。

![表格公式与结果预览](../assets/gotformula.png)

上传一段视频后要求核对画面和讲解。视觉模型读取选出的画面，语音模型转写原声，助手展示依据和核对结果。

![视频画面与原声核对结果](../assets/bothOut.png)

## 资料、记忆和备份

在 **项目知识库** 选项目、导入自己的资料，提问后展开原文核对来源和版本。文档变化后更新项目中的材料。第 46–54 页介绍导入、更新、移除与备份。

![展开项目知识库中的原文与出处](../assets/kbOut.png)

在 **长期记忆** 查看助手提炼的候选内容，核对项目和文字后确认保存。换电脑或升级前，先按教程备份项目资料和记忆。

![保存项目记忆前的确认窗口](../assets/confirmMem.png)

## 遇到问题

| 看到的情况 | 处理方法 |
| --- | --- |
| 显示 Ollama 未连接 | 从开始菜单打开 Ollama，等待应用启动，回到模型中心刷新。见第 70 页。 |
| 已连接，列表为空 | 打开 Ollama 核对当前模型目录和下载状态，再刷新。见第 71 页。 |
| 听写或看图要求重新选型号 | 核对该型号支持的能力，回到按任务分配保存对应选择。见第 72 页。 |
| 本地文件启动失败 | 核对文件是否移动、SHA-256 是否匹配、视觉投影是否对应，按第 73–77 页重新登记。 |

[自选 Agent 接入](../src/bridge.py)见第 68–69 页。直接使用小狗助手时，完成模型接入即可。
