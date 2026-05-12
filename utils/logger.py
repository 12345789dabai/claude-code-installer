import sys
import os
import datetime


class Logger:
    """日志工具：同时输出到 GUI（回调）和文件。"""

    def __init__(self, log_dir=None):
        if log_dir is None:
            log_dir = os.path.join(os.path.expanduser("~"), ".claude-installer")
        os.makedirs(log_dir, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self._file_path = os.path.join(log_dir, f"install_{timestamp}.log")
        self._file = open(self._file_path, "w", encoding="utf-8")
        self._gui_callbacks = []

    def on_gui_message(self, callback):
        """注册 GUI 回调，接收 (message, level)"""
        self._gui_callbacks.append(callback)

    def _write(self, message, level="INFO"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}"
        self._file.write(line + "\n")
        self._file.flush()
        for cb in self._gui_callbacks:
            cb(message, level)

    def info(self, message):
        self._write(message, "INFO")

    def warning(self, message):
        self._write(message, "WARN")

    def error(self, message):
        self._write(message, "ERROR")

    def success(self, message):
        self._write(message, "SUCCESS")

    def debug(self, message):
        self._write(message, "DEBUG")

    def close(self):
        self._file.close()

    @property
    def file_path(self):
        return self._file_path
