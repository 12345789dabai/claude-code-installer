import tkinter as tk
from tkinter import ttk


class ErrorDialog:
    """出错处理浮层，提供重试/跳过/查看日志/复制日志功能。"""

    def __init__(self, parent, step_label, description, error_msg=None):
        self.result = None  # "retry", "skip", None

        self._dialog = tk.Toplevel(parent)
        self._dialog.title("安装出错")
        self._dialog.geometry("480x280")
        self._dialog.resizable(False, False)
        self._dialog.transient(parent)
        self._dialog.grab_set()

        # 居中显示
        self._dialog.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 480) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - 280) // 2
        self._dialog.geometry(f"+{x}+{y}")

        self._build_ui(step_label, description, error_msg)

    def _build_ui(self, step_label, description, error_msg):
        # 图标 + 标题
        header = ttk.Frame(self._dialog, padding=(20, 15, 20, 5))
        header.pack(fill="x")

        ttk.Label(
            header,
            text="✗",
            font=("Segoe UI", 28),
            foreground="#F44336",
        ).pack(side="left", padx=(0, 10))

        text_frame = ttk.Frame(header)
        text_frame.pack(side="left", fill="x", expand=True)
        ttk.Label(
            text_frame,
            text=f"{step_label} 执行失败",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            text_frame,
            text=description,
            font=("Segoe UI", 9),
            foreground="#666666",
        ).pack(anchor="w")

        # 错误信息
        msg_frame = ttk.Frame(self._dialog, padding=(20, 5, 20, 5))
        msg_frame.pack(fill="both", expand=True)

        ttk.Label(
            msg_frame,
            text="建议操作：",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        suggestions = ttk.Label(
            msg_frame,
            text="• 检查网络连接是否正常\n• 确认防火墙未拦截\n• 或者选择「跳过」继续后续步骤",
            font=("Segoe UI", 9),
            foreground="#555555",
            justify="left",
        )
        suggestions.pack(anchor="w", padx=(10, 0), pady=(2, 5))

        # 按钮区域
        btn_frame = ttk.Frame(self._dialog, padding=(20, 5, 20, 15))
        btn_frame.pack(fill="x")

        ttk.Button(
            btn_frame,
            text="重试",
            command=lambda: self._on_click("retry"),
            width=12,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="跳过此步",
            command=lambda: self._on_click("skip"),
            width=12,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="取消安装",
            command=lambda: self._on_click("cancel"),
            width=12,
        ).pack(side="right")

    def _on_click(self, action):
        self.result = action
        self._dialog.destroy()

    def wait_result(self):
        """等待用户操作，返回 'retry', 'skip', 或 'cancel'。"""
        self._dialog.wait_window()
        return self.result
