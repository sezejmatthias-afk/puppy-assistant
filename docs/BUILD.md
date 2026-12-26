# 从源码运行与构建小狗助手 5.1

[使用现成程序](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-Windows-x64.zip) · [图文说明](INSTALL.md) · [部署资料](DEPLOYMENT.md) · [项目首页](../README.md)

## 工程结构

| 路径 | 内容 |
| --- | --- |
| [src/dog.py](../src/dog.py) · [localapp.py](../src/localapp.py) | Windows 入口、本地 Web 窗口、命令参数与自检 |
| [ui.html](../src/ui.html) · [ui.css](../src/ui.css) · [ui.js](../src/ui.js) | 聊天界面、模型中心、资料和办公操作 |
| [hub5.py](../src/hub5.py) · [core.py](../src/core.py) · [services.py](../src/services.py) · [engine5.py](../src/engine5.py) | 按任务分配、Ollama、本机及云端服务、直接加载 GGUF |
| [files.py](../src/files.py) · [office.py](../src/office.py) · [workshop.py](../src/workshop.py) | 读取、检索、编辑与导出办公文件 |
| [asr.py](../src/asr.py) · [focus.py](../src/focus.py) · [voice.py](../src/voice.py) · [longjob.py](../src/longjob.py) | 录音、视频取帧、语音和长任务 |
| [knowledge.py](../src/knowledge.py) · [library.py](../src/library.py) · [journal.py](../src/journal.py) | 项目知识库、记忆和本地记录 |
| [bridge.py](../src/bridge.py) · [material.py](../src/material.py) | MCP 接口、材料选取和授权 |
| [Samples](../src/Samples/) · [tools](../tools/) | 七份练习材料、运行组件核验、构建及自检 |

## 1 还原依赖

开发环境采用 Windows x64、Python 3.12（含 Tcl/Tk）和 Edge 或 Chrome。以下 PowerShell 命令从指定版本取得源码。下载 [源码 ZIP](https://github.com/sezejmatthias-afk/puppy-assistant/archive/refs/tags/v5.1-r1.zip) 的用户在解压后的仓库根目录打开 PowerShell，从第三行开始。

```powershell
git clone --branch v5.1-r1 --depth 1 https://github.com/sezejmatthias-afk/puppy-assistant.git
cd puppy-assistant
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools\setup_runtime.py
```

最后一步只取本版本的 [Windows CPU 运行组件](https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/v5.1-r1/Puppy-Assistant-5.1-CPU-Runtime.zip)，校验 ZIP 与内部 24 个文件的 SHA-256，再放到 `src\engine`。看到 `CPU runtime OK` 表示核验通过。若已手动下载，把 ZIP 放在仓库根目录，最后一行改用以下命令。

```powershell
.\.venv\Scripts\python.exe tools\setup_runtime.py .\Puppy-Assistant-5.1-CPU-Runtime.zip
```

运行组件取自 [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) 的 Windows x64 CPU 文件。查看 [逐文件校验值](../tools/runtime.json)、[llama.cpp 许可](../src/engine/LICENSE-llama.cpp)、[LLVM OpenMP 许可](../src/engine/LICENSE-LLVM-OpenMP)。自己的模型文件放在项目外，按[安装说明](INSTALL.md)登记。

## 2 验证源码

```powershell
.\.venv\Scripts\python.exe tools\smoke.py
```

自检在临时用户目录中读取练习材料，验证 PDF、Excel、Word、PPT、音视频处理、UI 资源和本地引擎版本。随后模拟三个 MCP 客户端的初始化与工具发现。成功时显示 `OK FILES OFFICE UI 8`，再分别显示 `cn`、`qoder`、`codex` 和 `MCP OK (8 tools)`。这个检查无需模型或 API 密钥。

开发调试可运行 `.\.venv\Scripts\python.exe src\dog.py`。交互模式使用当前 Windows 用户的 `%LOCALAPPDATA%\X7Desk`。已有正式数据的开发者请在独立测试账户调试。右键菜单、桌面集成及 MCP 工具子进程使用打包后的 exe。

## 3 构建和复查

```powershell
.\.venv\Scripts\python.exe tools\build.py
.\.venv\Scripts\python.exe tools\smoke.py ".\dist\小狗助手.exe"
```

PyInstaller 将工作文件放在 `build`，生成 `dist\小狗助手.exe`。重复构建前先另存要保留的旧编译结果。脚本只指定界面、模板、练习文件、许可证与清单中的引擎组件。生成物的哈希随构建环境变化，下载校验值只对应 GitHub 发行文件。

## 发布前

- 将程序、使用说明、MIT 文本和各项第三方声明放在一起。检查本次所用的实际依赖及许可。保留版本号、构建自检结果和 SHA-256 清单。
- 公开前逐项核对输入与解包清单。个人资料、模型文件、服务凭据、聊天记录、缓存、日志和开发环境留在本机。
- 服务与 Agent 需要按真实目标环境另做端到端测试。自检只验证本地样例和接口发现。
