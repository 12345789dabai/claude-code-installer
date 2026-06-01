import tkinter as tk
from tkinter import ttk, scrolledtext
import subprocess


class LogViewer:
    """完整日志查看器，独立窗口。"""

    def __init__(self, parent, logger):
        self._logger = logger
        self._window = tk.Toplevel(parent)
        self._window.title("安装日志")
        self._window.geometry("700x500")
        self._window.transient(parent)

        # 居中
        self._window.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 700) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - 500) // 2
        self._window.geometry(f"+{x}+{y}")

        # 工具栏
        toolbar = ttk.Frame(self._window, padding=(5, 5))
        toolbar.pack(fill="x")

        ttk.Button(
            toolbar,
            text="复制全部日志",
            command=self._copy_all,
        ).pack(side="left", padx=(0, 5))

        ttk.Button(
            toolbar,
            text="打开日志文件",
            command=self._open_file,
        ).pack(side="left")

        ttk.Label(
            toolbar,
            text=f"日志文件: {logger.file_path}",
            font=("Segoe UI", 8),
            foreground="#888888",
        ).pack(side="right")

        # 日志文本
        self._text = scrolledtext.ScrolledText(
            self._window,
            font=("Consolas", 10),
            wrap="word",
            state="disabled",
        )
        self._text.pack(fill="both", expand=True, padx=5, pady=(0, 5))

        # 加载已有日志
        try:
            with open(logger.file_path, "r", encoding="utf-8") as f:
                content = f.read()
            self._text.configure(state="normal")
            self._text.insert("end", content)
            self._text.see("end")
            self._text.configure(state="disabled")
        except Exception:
            pass

        self._window.protocol("WM_DELETE_WINDOW", self._window.destroy)

    def _copy_all(self):
        self._text.configure(state="normal")
        content = self._text.get("1.0", "end-1c")
        self._text.configure(state="disabled")
        self._window.clipboard_clear()
        self._window.clipboard_append(content)

    def _open_file(self):
        try:
            subprocess.run(["notepad.exe", self._logger.file_path])
        except Exception:
            pass
