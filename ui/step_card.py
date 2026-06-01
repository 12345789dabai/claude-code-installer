import tkinter as tk
from tkinter import ttk


class StepCard(ttk.Frame):
    """单个步骤卡片组件，显示状态、进度、可展开日志。"""

    STATUS_SYMBOLS = {
        "idle": " ",
        "running": "▶",
        "success": "✓",
        "failed": "✗",
        "skipped": "—",
        "paused": "⏸",
    }

    STATUS_COLORS = {
        "idle": "#888888",
        "running": "#2196F3",
        "success": "#4CAF50",
        "failed": "#F44336",
        "skipped": "#FF9800",
        "paused": "#FF9800",
    }

    def __init__(self, parent, step_name, label, description, **kwargs):
        super().__init__(parent, **kwargs)
        self.step_name = step_name
        self.label = label
        self.description = description
        self._status = "idle"
        self._progress = 0.0
        self._expanded = False
        self._log_lines = []

        self._build_ui()

    def _build_ui(self):
        self.configure(padding=(10, 5), relief="flat")

        # 主行：状态图标 + 名称 + 进度条 + 展开按钮
        self._top_frame = ttk.Frame(self)
        self._top_frame.pack(fill="x", padx=5, pady=2)

        # 状态图标
        self._status_label = ttk.Label(
            self._top_frame,
            text="  ",
            font=("Segoe UI", 12, "bold"),
            width=2,
        )
        self._status_label.pack(side="left", padx=(0, 5))

        # 名称
        self._name_label = ttk.Label(
            self._top_frame,
            text=self.label,
            font=("Segoe UI", 10),
        )
        self._name_label.pack(side="left")

        # 描述
        self._desc_label = ttk.Label(
            self._top_frame,
            text=f"— {self.description}",
            font=("Segoe UI", 9),
            foreground="#888888",
        )
        self._desc_label.pack(side="left", padx=(10, 0))

        # 弹性空间
        ttk.Label(self._top_frame, text="").pack(side="left", fill="x", expand=True)

        # 进度百分比
        self._pct_label = ttk.Label(
            self._top_frame,
            text="",
            font=("Segoe UI", 9),
            width=6,
        )
        self._pct_label.pack(side="right", padx=(5, 0))

        # 展开按钮
        self._toggle_btn = ttk.Label(
            self._top_frame,
            text="▼",
            font=("Segoe UI", 8),
            cursor="hand2",
        )
        self._toggle_btn.pack(side="right", padx=(5, 0))
        self._toggle_btn.bind("<Button-1>", self._toggle_expand)

        # 进度条
        self._progress_bar = ttk.Progressbar(
            self,
            mode="determinate",
            length=200,
        )
        self._progress_bar.pack(fill="x", padx=5, pady=(0, 2))

        # 日志区域（默认隐藏）
        self._log_frame = ttk.Frame(self)
        self._log_text = tk.Text(
            self._log_frame,
            height=5,
            font=("Consolas", 9),
            fg="#333333",
            bg="#F5F5F5",
            wrap="word",
            state="disabled",
            relief="flat",
            borderwidth=1,
        )
        self._log_scroll = ttk.Scrollbar(
            self._log_frame,
            orient="vertical",
            command=self._log_text.yview,
        )
        self._log_text.configure(yscrollcommand=self._log_scroll.set)
        self._log_text.pack(side="left", fill="both", expand=True)
        self._log_scroll.pack(side="right", fill="y")

        # 分隔线
        self._sep = ttk.Separator(self, orient="horizontal")

        self._update_display()

    def _toggle_expand(self, event=None):
        self._expanded = not self._expanded
        if self._expanded:
            self._log_frame.pack(fill="both", expand=True, padx=5, pady=2)
            self._sep.pack(fill="x", pady=(5, 0))
            self._toggle_btn.configure(text="▲")
        else:
            self._log_frame.pack_forget()
            self._sep.pack_forget()
            self._toggle_btn.configure(text="▼")
        # XXX: 通知父容器重新布局
        self.event_generate("<<StepCardToggle>>")

    def set_status(self, status):
        self._status = status
        self._update_display()

    def set_progress(self, value):
        """设置进度 (0.0 ~ 1.0)。"""
        self._progress = max(0.0, min(1.0, value))
        self._progress_bar["value"] = self._progress * 100
        self._pct_label.configure(text=f"{int(self._progress * 100)}%")
        self._update_display()

    def add_log(self, message, level="INFO"):
        """添加日志行。"""
        self._log_lines.append((message, level))
        if self._log_text:
            self._log_text.configure(state="normal")
            color = {
                "INFO": "#333333",
                "WARN": "#FF9800",
                "ERROR": "#F44336",
                "SUCCESS": "#4CAF50",
                "DEBUG": "#888888",
            }.get(level, "#333333")
            self._log_text.insert("end", message + "\n")
            self._log_text.tag_add(level, "end-2l", "end-1l")
            self._log_text.tag_configure(level, foreground=color)
            self._log_text.see("end")
            self._log_text.configure(state="disabled")

        # 自动展开日志区域（出错时）
        if level in ("ERROR", "WARN"):
            if not self._expanded:
                self._toggle_expand()

    def _update_display(self):
        symbol = self.STATUS_SYMBOLS.get(self._status, " ")
        color = self.STATUS_COLORS.get(self._status, "#888888")
        self._status_label.configure(text=symbol, foreground=color)
        self._name_label.configure(foreground=color if self._status == "failed" else "#000000")
