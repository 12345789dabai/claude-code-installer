import os
import json
import tempfile
import urllib.request
import urllib.error
import zipfile
import re

from core.config import CCSWITCH_API_LATEST, CCSWITCH_FALLBACK_URLS, CC_SWITCH_DIR


def _get_github_latest_url(logger):
    """从 GitHub API 获取最新版 Windows Portable 下载链接。"""
    try:
        req = urllib.request.Request(
            CCSWITCH_API_LATEST,
            headers={"User-Agent": "ClaudeCodeInstaller/1.0", "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        tag = data.get("tag_name", "")
        assets = data.get("assets", [])

        if logger:
            logger.info(f"cc-switch 最新版: {tag}")

        # 找 Windows Portable zip 文件
        for asset in assets:
            name = asset["name"]
            url = asset["browser_download_url"]
            # 匹配 CC-Switch-v*-Windows-Portable.zip 或 CC-Switch-v*-Windows.zip
            if "windows" in name.lower() and name.endswith(".zip"):
                if logger:
                    logger.info(f"找到下载文件: {name}")
                return url, name

        logger.warning("GitHub API 未找到 Windows 版压缩包")
        return None, None

    except (urllib.error.URLError, json.JSONDecodeError, KeyError) as e:
        if logger:
            logger.warning(f"GitHub API 请求失败: {e}")
        return None, None


def _download_file(url, dest, logger, on_progress):
    """下载文件并报告进度。"""
    try:
        def report(block_count, block_size, total_size):
            if total_size > 0:
                on_progress(min(block_count * block_size / total_size, 1.0))

        urllib.request.urlretrieve(url, dest, reporthook=report)
        return True
    except Exception as e:
        if logger:
            logger.error(f"下载失败: {e}")
        return False


def run(logger, on_progress):
    """安装 cc-switch。"""
    on_progress(0)

    # 检查是否已安装
    ccswitch_exe = os.path.join(CC_SWITCH_DIR, "cc-switch.exe")
    if os.path.exists(ccswitch_exe):
        logger.success(f"cc-switch 已安装: {CC_SWITCH_DIR}")
        on_progress(1.0)
        return True

    os.makedirs(CC_SWITCH_DIR, exist_ok=True)
    temp_dir = None

    try:
        logger.info("从 GitHub 获取最新版 cc-switch...")
        on_progress(0.1)

        # 通过 API 获取下载链接
        download_url, filename = _get_github_latest_url(logger)

        if not download_url:
            logger.warning("GitHub API 获取失败，尝试备用链接...")
            logger.info(f"请手动访问下载: {CCSWITCH_FALLBACK_URLS[0]}")
            logger.info(f"解压到: {CC_SWITCH_DIR}")
            on_progress(1.0)
            return True

        # 下载
        temp_dir = tempfile.mkdtemp(prefix="ccswitch_")
        zip_path = os.path.join(temp_dir, filename or "cc-switch.zip")

        logger.info(f"正在下载: {filename}")
        on_progress(0.15)

        success = _download_file(download_url, zip_path, logger, lambda p: on_progress(0.15 + p * 0.55))
        if not success:
            logger.error("cc-switch 下载失败，请手动下载")
            logger.info(f"下载地址: {CCSWITCH_FALLBACK_URLS[0]}")
            on_progress(1.0)
            return True

        on_progress(0.7)

        # 解压
        try:
            with zipfile.ZipFile(zip_path, 'r') as zf:
                zf.extractall(CC_SWITCH_DIR)
            logger.success(f"cc-switch 已解压到: {CC_SWITCH_DIR}")
        except zipfile.BadZipFile:
            logger.warning("下载文件损坏，请手动从 GitHub 下载")
            logger.info(f"  {CCSWITCH_FALLBACK_URLS[0]}")
            on_progress(1.0)
            return True

        on_progress(0.85)

        # 验证
        if os.path.exists(ccswitch_exe):
            logger.success("cc-switch 安装成功")
        else:
            # 可能解压后 exe 在子目录里，找一下
            found = False
            for root, dirs, files in os.walk(CC_SWITCH_DIR):
                for f in files:
                    if f.lower() == "cc-switch.exe":
                        src = os.path.join(root, f)
                        dst = os.path.join(CC_SWITCH_DIR, "cc-switch.exe")
                        os.rename(src, dst)
                        logger.info(f"已将 cc-switch.exe 移动到: {CC_SWITCH_DIR}")
                        found = True
                        break
                if found:
                    break

            if found:
                logger.success("cc-switch 安装成功")
            else:
                logger.warning("cc-switch 解压完成但未找到主程序，请检查目录")

        on_progress(1.0)
        return True

    except Exception as e:
        logger.error(f"cc-switch 安装异常: {e}")
        logger.info(f"请手动从 GitHub 下载: {CCSWITCH_FALLBACK_URLS[0]}")
        return True
    finally:
        if temp_dir is not None:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
