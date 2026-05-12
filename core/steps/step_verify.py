import os
from core.config import CLAUDE_EXE, LOCAL_BIN, CC_SWITCH_DIR, CLAUDE_JSON
from utils.powershell import run_powershell_silent


def run(logger, on_progress):
    """验证安装结果。"""
    on_progress(0)

    logger.info("===== 验证安装结果 =====")
    results = []

    # 1. 验证 Claude Code
    on_progress(0.1)
    if os.path.exists(CLAUDE_EXE):
        rc, ver = run_powershell_silent(f'& "{CLAUDE_EXE}" --version')
        version = ver.strip() if rc == 0 else "版本获取失败"
        logger.success(f"✓ Claude Code: 已安装（{version}）")
        results.append(("Claude Code", True, version))
    else:
        logger.error(f"✗ Claude Code: 未找到（{CLAUDE_EXE}）")
        results.append(("Claude Code", False, "未安装"))

    # 2. 验证 PATH
    on_progress(0.3)
    import subprocess
    try:
        proc = subprocess.run(
            "where claude",
            capture_output=True,
            text=True,
            timeout=10,
            shell=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if proc.returncode == 0:
            logger.success(f"✓ PATH: claude 命令可用（{proc.stdout.strip()}）")
            results.append(("PATH 配置", True, "正常"))
        else:
            logger.warning("⚠ PATH: claude 命令未在 PATH 中找到")
            results.append(("PATH 配置", False, "未在 PATH 中"))
    except Exception as e:
        logger.warning(f"⚠ PATH 检测异常: {e}")
        results.append(("PATH 配置", False, str(e)))

    # 3. 验证 cc-switch
    on_progress(0.5)
    ccswitch_exe = os.path.join(CC_SWITCH_DIR, "cc-switch.exe")
    if os.path.exists(ccswitch_exe):
        logger.success(f"✓ cc-switch: 已安装（{CC_SWITCH_DIR}）")
        results.append(("cc-switch", True, "已安装"))
    elif os.path.isdir(CC_SWITCH_DIR):
        logger.info(f"○ cc-switch: 目录存在（{CC_SWITCH_DIR}）")
        results.append(("cc-switch", True, "目录存在"))
    else:
        logger.warning("⚠ cc-switch: 未安装")
        results.append(("cc-switch", False, "未安装"))

    # 4. 验证登录绕过
    on_progress(0.7)
    if os.path.exists(CLAUDE_JSON):
        try:
            import json
            with open(CLAUDE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("hasCompletedOnboarding") is True:
                logger.success("✓ 登录绕过: 已配置")
                results.append(("登录绕过", True, "已配置"))
            else:
                logger.warning("⚠ 登录绕过: 文件存在但未配置")
                results.append(("登录绕过", False, "未配置"))
        except Exception:
            logger.warning("⚠ 登录绕过: 文件解析失败")
            results.append(("登录绕过", False, "文件损坏"))
    else:
        logger.warning("⚠ 登录绕过: 未配置")
        results.append(("登录绕过", False, "文件不存在"))

    # 5. Git 验证
    on_progress(0.9)
    try:
        proc = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if proc.returncode == 0:
            logger.success(f"✓ Git: {proc.stdout.strip()}")
            results.append(("Git", True, proc.stdout.strip()))
        else:
            logger.warning("⚠ Git: 未安装")
            results.append(("Git", False, "未安装"))
    except FileNotFoundError:
        logger.warning("⚠ Git: 未安装")
        results.append(("Git", False, "未安装"))

    on_progress(1.0)

    # 总结
    success_count = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    logger.info("")
    logger.info(f"===== 安装报告: {success_count}/{total} 项通过 =====")

    all_ok = success_count == total
    if all_ok:
        logger.success("所有组件安装完成！现在可以打开终端输入「claude」开始使用。")
    else:
        logger.warning("部分组件未完成，请根据上方提示手动处理。")

    return all_ok
