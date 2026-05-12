import os
import json
import shutil

from core.config import CLAUDE_JSON


def run(logger, on_progress):
    """配置登录绕过。"""
    on_progress(0)

    logger.info("配置 Claude Code 登录绕过...")

    backup_path = None
    data = {}

    # 检查是否已存在
    if os.path.exists(CLAUDE_JSON):
        logger.info("检测到已有 .claude.json 文件")
        try:
            with open(CLAUDE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"现有文件解析失败，将重建: {e}")
            data = {}

        # 备份
        backup_path = CLAUDE_JSON + ".bak"
        try:
            shutil.copy2(CLAUDE_JSON, backup_path)
            logger.info(f"已备份原文件: {backup_path}")
        except Exception as e:
            logger.warning(f"备份失败: {e}")

        on_progress(0.3)

    # 设置 onboarding 标志
    if data.get("hasCompletedOnboarding") is True:
        logger.success("登录绕过已配置")
        on_progress(1.0)
        return True

    data["hasCompletedOnboarding"] = True

    try:
        with open(CLAUDE_JSON, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.success(f"已写入: {CLAUDE_JSON}")
        on_progress(1.0)
        return True
    except Exception as e:
        logger.error(f"写入 .claude.json 失败: {e}")
        return False
