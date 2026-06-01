from core.path_manager import ensure_path_entry
from core.config import LOCAL_BIN


def run(logger, on_progress):
    """配置 PATH 环境变量。"""
    on_progress(0)

    logger.info("配置 PATH 环境变量...")

    # 需要添加的路径（使用 %USERPROFILE% 变量形式）
    path_entry = "%USERPROFILE%\\.local\\bin"

    changed, message = ensure_path_entry(path_entry, logger=logger)

    on_progress(0.5)

    # 同时检查 node_modules/.bin（部分 Claude Code 功能可能需要）
    extra_path = "%USERPROFILE%\\AppData\\Roaming\\npm"
    ensure_path_entry(extra_path, logger=logger)

    on_progress(1.0)

    if changed or "成功" in message:
        logger.success("PATH 配置完成，重启终端后生效")
    else:
        logger.info("PATH 已正确配置")

    return True
