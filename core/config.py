import os

APP_NAME = "Claude Code 自动安装工具"
APP_VERSION = "1.0.0"

USER_HOME = os.path.expanduser("~")
LOCAL_BIN = os.path.join(USER_HOME, ".local", "bin")
LOCAL_SHARE = os.path.join(USER_HOME, ".local", "share", "claude")
CC_SWITCH_DIR = os.path.join(USER_HOME, "cc-switch")
CLAUDE_JSON = os.path.join(USER_HOME, ".claude.json")

CLAUDE_EXE = os.path.join(LOCAL_BIN, "claude.exe")

# URL 配置
URLS = {
    "storage_google": "https://storage.googleapis.com",
    "daheiai": "https://daheiai.com",
    "claude_ai": "https://claude.ai",
    "cc_script": "https://daheiai.com/cc.ps1",
    "cc_script_official": "https://claude.ai/install.ps1",
}

# Git 下载地址
GIT_DOWNLOAD_URL = (
    "https://github.com/git-for-windows/git/releases/download/"
    "v2.48.1.windows.1/Git-2.48.1-64-bit.exe"
)
GIT_FALLBACK_URLS = [
    # 蓝奏云（教程提供的）
]

# cc-switch 下载地址（GitHub 官方源）
CCSWITCH_REPO = "farion1231/cc-switch"
CCSWITCH_API_LATEST = f"https://api.github.com/repos/{CCSWITCH_REPO}/releases/latest"
CCSWITCH_FALLBACK_URLS = [
    "https://github.com/farion1231/cc-switch/releases",
]

# 步骤名称
STEPS = [
    "network",
    "git",
    "claude_code",
    "path",
    "ccswitch",
    "onboarding",
    "verify",
]

STEP_NAMES = {
    "network": "网络环境检测",
    "git": "Git Bash 安装",
    "claude_code": "Claude Code 安装",
    "path": "PATH 环境变量配置",
    "ccswitch": "cc-switch 安装",
    "onboarding": "登录绕过配置",
    "verify": "验证完成",
}

STEP_DESCRIPTIONS = {
    "network": "检测安装所需网站能否正常访问",
    "git": "下载并安装 Git Bash（如已安装则跳过）",
    "claude_code": "下载并安装 Claude Code 本体",
    "path": "将 Claude Code 所在目录添加到系统 PATH",
    "ccswitch": "下载并安装 cc-switch 多模型切换工具",
    "onboarding": "跳过 Claude Code 初始登录引导",
    "verify": "验证所有安装是否正确完成",
}
