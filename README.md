# 🛠️ Claude Code Installer

> **Claude Code 一键安装工具** — 自动安装所有依赖，配置环境，开箱即用

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Windows](https://img.shields.io/badge/Windows-10%2F11-blue.svg)](https://microsoft.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 项目亮点

- **⚡ 一键安装** — 双击运行，自动安装所有组件
- **🔧 环境配置** — 自动配置 Git Bash、环境变量、登录绕过
- **🔄 模型切换** — 集成 cc-switch，支持多模型切换
- **📊 可视化界面** — 清晰的安装进度和状态显示
- **🛡️ 安全可靠** — 不含恶意代码，开源透明

## 📦 安装内容

| 组件 | 说明 |
|------|------|
| **Git Bash** | Unix 风格终端环境 |
| **Claude Code** | Anthropic 官方 CLI 工具 |
| **cc-switch** | 模型切换工具，支持多 API 中转 |
| **环境变量** | 自动配置 PATH，全局可用 |
| **登录绕过** | 配置代理，无需官方登录 |

## 🚀 快速开始

### 一键安装

1. 下载 `ClaudeCodeInstaller.exe`
2. 双击运行
3. 点击 **「开始安装」**
4. 等待几分钟，所有组件自动装好
5. 完成后打开终端（cmd 或 PowerShell），输入 `claude` 测试

### 验证安装

```bash
# 打开终端，输入
claude

# 如果显示 Claude Code 界面，说明安装成功
```

## 📁 项目结构

```
claude-code-installer/
├── main.py                # 程序入口
├── requirements.txt       # Python 依赖
├── 使用说明.md             # 详细使用文档
├── core/
│   ├── config.py          # 配置管理
│   ├── engine.py          # 安装引擎
│   ├── path_manager.py    # 路径管理
│   └── steps/             # 安装步骤
│       ├── git.py         # Git 安装
│       ├── claude.py      # Claude Code 安装
│       ├── cc_switch.py   # cc-switch 安装
│       └── env.py         # 环境变量配置
├── ui/
│   ├── app.py             # 主窗口
│   ├── main_page.py       # 主页面
│   ├── step_card.py       # 步骤卡片组件
│   ├── log_viewer.py      # 日志查看器
│   └── error_dialog.py    # 错误对话框
└── utils/
    ├── logger.py          # 日志工具
    └── powershell.py      # PowerShell 执行工具
```

## 🔧 配置 cc-switch

cc-switch 是模型切换工具，安装后位于 `C:\Users\你的用户名\cc-switch\` 目录下。

### 启动 cc-switch

双击 `cc-switch.exe` 打开，界面如下：

```
┌──────────────────────────────────────┐
│  □ 启用代理    设置    ...            │
│                                      │
│  [Claude图标] [GPT图标] [其他图标]    │
│                                      │
│  渠道列表                            │
│  ─────────────────────               │
│  (空白)                              │
│                                      │
│  [+ 添加渠道]                        │
└──────────────────────────────────────┘
```

### 添加渠道（以 DeepSeek 为例）

点击 **「+ 添加渠道」**，填写以下内容：

| 字段 | 填写内容 |
|------|---------|
| **名称** | 随意填写，如 `DeepSeek` |
| **API 地址** | `https://api.deepseek.com` |
| **API Key** | 填入你的 DeepSeek API 密钥 |
| **模型** | `deepseek-chat` |

### 启用渠道

1. 点击 cc-switch 界面上的 **Claude 图标**（默认第一个位置）
2. 在渠道列表中找到刚添加的渠道，勾选启用
3. 确保左上角「启用代理」已勾选

## 🔑 获取 API Key

### DeepSeek（推荐，性价比高）

1. 访问 https://platform.deepseek.com
2. 注册账号并登录
3. 左侧导航找到 **「API Keys」**
4. 点击 **「创建 API Key」**
5. 复制生成的密钥（以 `sk-` 开头）

### 其他厂商

| 厂商 | 官网 | 备注 |
|------|------|------|
| **智谱 GLM** | open.bigmodel.cn | 有免费额度 |
| **MiniMax** | platform.minimaxi.com | 国产 |
| **Kimi** | platform.moonshot.cn | 国产 |
| **中转 API** | daheiai.com | 可调用 Claude/GPT，需付费 |
| **OpenAI** | platform.openai.com | 需海外支付方式 |

## 🛠️ 技术栈

| 层 | 技术 | 说明 |
|----|------|------|
| **UI 框架** | Tkinter | Python 内置 GUI |
| **脚本执行** | PowerShell | Windows 命令行 |
| **安装引擎** | 自定义 Engine | 模块化安装步骤 |
| **日志系统** | 自定义 Logger | 实时显示安装进度 |

## 📋 安装步骤详解

### 1. Git Bash 安装

```bash
# 下载并安装 Git for Windows
# 配置 Git 环境变量
```

### 2. Claude Code 安装

```bash
# 通过 npm 全局安装
npm install -g @anthropic-ai/claude-code
```

### 3. cc-switch 安装

```bash
# 下载 cc-switch 可执行文件
# 配置到用户目录
```

### 4. 环境变量配置

```powershell
# 添加到 PATH
$env:PATH += ";C:\Users\用户名\cc-switch"
$env:PATH += ";C:\Program Files\Git\bin"
```

## ❓ 常见问题

### Q: 安装完成后输入 `claude` 提示找不到命令？

**解决方案：**
1. 重新打开一次终端
2. 如果还不行，检查 cc-switch 是否在后台运行
3. 确认环境变量配置正确

### Q: cc-switch 怎么判断是否正常工作？

**解决方案：**
1. cc-switch 界面中，启用渠道后该渠道会显示「已连接」
2. 状态指示灯变绿表示正常
3. 终端输入 `claude` 能正常对话即表示工作正常

### Q: 杀毒软件弹出提示怎么办？

**解决方案：**
1. 选择「仍要运行」即可
2. 软件不含任何恶意代码
3. 可以查看源代码确认安全性

### Q: 如何更新 Claude Code？

**解决方案：**
1. 重新运行本安装工具
2. 工具会自动检测已安装并跳过
3. 如需重新安装请先删除旧版

### Q: 如何切换不同的 API 厂商？

**解决方案：**
1. 打开 cc-switch
2. 添加新的渠道（填入对应的 API 地址和 Key）
3. 启用新渠道，禁用旧渠道

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

- **GitHub**: [@12345789dabai](https://github.com/12345789dabai)
- **项目链接**: https://github.com/12345789dabai/claude-code-installer

---

⭐ 如果这个项目对你有帮助，请给个 Star 支持一下！
