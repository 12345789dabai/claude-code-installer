import winreg
import ctypes
from ctypes import wintypes

WM_SETTINGCHANGE = 0x001A
HWND_BROADCAST = wintypes.HWND(0xFFFF)


def _notify_environment_change():
    """广播环境变量更改通知。"""
    try:
        ctypes.windll.user32.SendMessageTimeoutW(
            HWND_BROADCAST,
            WM_SETTINGCHANGE,
            0,
            "Environment",
            0x0002,  # SMTO_ABORTIFHUNG
            5000,
            None,
        )
    except Exception:
        pass


def get_user_path():
    """读取用户 PATH（注册表 HKCU\\Environment）。"""
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            "Environment",
            0,
            winreg.KEY_READ,
        ) as key:
            value, _ = winreg.QueryValueEx(key, "PATH")
            return value or ""
    except FileNotFoundError:
        return ""


def set_user_path(new_path):
    """写入用户 PATH。"""
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            "Environment",
            0,
            winreg.KEY_SET_VALUE,
        ) as key:
            winreg.SetValueEx(key, "PATH", 0, winreg.REG_EXPAND_SZ, new_path)
        _notify_environment_change()
        return True
    except Exception:
        return False


def ensure_path_entry(entry, logger=None):
    """确保 entry 在用户 PATH 中，如果不在则追加。

    Args:
        entry: 要添加的路径（如 %USERPROFILE%/.local/bin）
        logger: Logger 实例

    Returns:
        (changed: bool, message: str)
    """
    current = get_user_path()

    # 规范化路径比较
    import os
    expanded_entry = os.path.expandvars(entry)
    normalized_entry = os.path.normpath(expanded_entry).lower()

    # 检查是否已存在
    parts = current.split(";")
    for part in parts:
        try:
            if os.path.normpath(os.path.expandvars(part)).lower() == normalized_entry:
                if logger:
                    logger.info(f"PATH 已包含 {entry}，无需添加")
                return False, "已在 PATH 中"
        except Exception:
            continue

    # 追加
    if current and not current.endswith(";"):
        current += ";"
    current += entry

    success = set_user_path(current)
    if success:
        if logger:
            logger.success(f"已将 {entry} 添加到 PATH")
        return True, "添加成功"
    else:
        if logger:
            logger.error(f"添加 {entry} 到 PATH 失败")
        return False, "添加失败"
