import os
import subprocess
import tempfile
import urllib.request
import shutil

from core.config import GIT_DOWNLOAD_URL, USER_HOME


def _is_git_installed():
    """检测 Git 是否已安装。"""
    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.returncode == 0, result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False, ""


def _download_file(url, dest, logger, on_progress):
    """下载文件并报告进度。"""
    logger.info(f"开始下载: {url}")

    def report(block_count, block_size, total_size):
        if total_size > 0:
            percent = min(block_count * block_size / total_size, 1.0)
            on_progress(percent)

    try:
        urllib.request.urlretrieve(url, dest, reporthook=report)
        return True
    except Exception as e:
        logger.error(f"下载失败: {e}")
        return False


def run(logger, on_progress):
    """安装 Git Bash（如果未安装）。"""
    on_progress(0)

    installed, version = _is_git_installed()
    if installed:
        logger.success(f"Git 已安装: {version}")
        on_progress(1.0)
        return True

    logger.info("未检测到 Git，开始下载安装...")
    on_progress(0.05)

    # 下载到临时目录
    temp_dir = tempfile.mkdtemp(prefix="git_install_")
    installer_path = os.path.join(temp_dir, "Git-64-bit.exe")

    try:
        success = _download_file(GIT_DOWNLOAD_URL, installer_path, logger, lambda p: on_progress(0.05 + p * 0.6))
        if not success:
            logger.error("Git 下载失败，请手动安装")
            return False

        on_progress(0.7)
        logger.info("开始静默安装 Git（安装到用户目录）...")

        # 静默安装到用户目录
        install_cmd = [
            installer_path,
            "/VERYSILENT",
            "/NORESTART",
            "/CURRENTUSER",
            "/SUPPRESSMSGBOXES",
            "/COMPONENTS=icons,ext,gitlfs,assoc",
        ]

        process = subprocess.run(
            install_cmd,
            capture_output=True,
            text=True,
            timeout=300,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

        if process.returncode != 0:
            logger.error(f"Git 安装失败，返回码: {process.returncode}")
            if process.stderr:
                logger.error(process.stderr)
            return False

        on_progress(0.85)
        logger.info("Git 安装完成，验证安装...")

        # 检查 Git 是否在 PATH 中
        installed, version = _is_git_installed()
        if installed:
            logger.success(f"Git 安装成功: {version}")
            on_progress(1.0)
            return True
        else:
            # Git 可能安装到了用户目录但还没在 PATH 中
            git_paths = [
                os.path.join(USER_HOME, "AppData", "Local", "Programs", "Git", "bin", "git.exe"),
                os.path.join(USER_HOME, "AppData", "Local", "Git", "bin", "git.exe"),
            ]
            for gp in git_paths:
                if os.path.exists(gp):
                    logger.success(f"Git 已安装（路径: {gp}）")
                    on_progress(1.0)
                    return True

            logger.warning("Git 安装完成但未在 PATH 中找到，可能需手动添加")
            return True

    except subprocess.TimeoutExpired:
        logger.error("Git 安装超时")
        return False
    except Exception as e:
        logger.error(f"Git 安装异常: {e}")
        return False
    finally:
        # 清理临时文件
        try:
            if os.path.exists(installer_path):
                os.remove(installer_path)
            os.rmdir(temp_dir)
        except Exception:
            pass
