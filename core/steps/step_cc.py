import os
from core.config import LOCAL_BIN, CLAUDE_EXE, URLS
from utils.powershell import run_powershell


def run(logger, on_progress):
    """安装 Claude Code 本体。"""
    on_progress(0)

    # 检查是否已安装
    if os.path.exists(CLAUDE_EXE):
        logger.info(f"检测到 Claude Code 已安装: {CLAUDE_EXE}")
        on_progress(1.0)
        return True

    logger.info("开始安装 Claude Code...")
    on_progress(0.1)

    # 安装完成后要验证的文件列表
    check_files = [CLAUDE_EXE]

    # 尝试官方脚本
    def on_output(line):
        if "Downloading" in line or "进度" in line:
            on_progress(0.3)
        elif "Installing" in line or "安装" in line:
            on_progress(0.6)
        elif "Success" in line or "成功" in line:
            on_progress(0.8)

    logger.info("正在从 daheiai.com 下载安装脚本...")
    code, lines = run_powershell(
        f'irm {URLS["cc_script"]} | iex',
        logger=logger,
        timeout=600,
        on_output=on_output,
    )

    # 如果 daheiai 源失败，尝试官方源
    if code != 0 or not any(os.path.exists(f) for f in check_files):
        logger.warning("daheiai 源安装失败，尝试官方源...")
        on_progress(0.4)
        code2, lines2 = run_powershell(
            f'irm {URLS["cc_script_official"]} | iex',
            logger=logger,
            timeout=600,
        )
        if code2 != 0:
            logger.error("官方源安装也失败")

    on_progress(0.9)

    # 验证安装
    if os.path.exists(CLAUDE_EXE):
        # 获取版本
        from utils.powershell import run_powershell_silent
        rc, ver = run_powershell_silent(f'& "{CLAUDE_EXE}" --version')
        version_str = ver.strip() if rc == 0 and ver else "未知版本"
        logger.success(f"Claude Code 安装成功: {version_str}")
        on_progress(1.0)
        return True
    else:
        logger.error(f"未找到 claude.exe（预期路径: {CLAUDE_EXE}）")
        return False
