import tkinter as tk
from tkinter import ttk

from core.config import STEPS, STEP_NAMES, STEP_DESCRIPTIONS
from ui.step_card import StepCard


class MainPage(ttk.Frame):
    """主界面：状态总览 + 一键安装面板 + 步骤卡片列表。"""

    def __init__(self, parent, logger, **kwargs):
        super().__init__(parent, **kwargs)
        self.logger = logger
        self._cards = {}
        self._start_callback = None
        self._current_step = None

        self._build_ui()
        self._connect_logger()

    def _build_ui(self):
        # 标题区
        title_frame = ttk.Frame(self, padding=(20, 10, 20, 5))
        title_frame.pack(fill="x")

        ttk.Label(
            title_frame,
            text="Claude Code 自动安装工具",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            title_frame,
            text="一键安装所有组件，自动配置环境",
            font=("Segoe UI", 10),
            foreground="#666666",
        ).pack(anchor="w", pady=(2, 0))

        # 步骤列表
        steps_frame = ttk.Frame(self, padding=(20, 5, 20, 5))
        steps_frame.pack(fill="both", expand=True)

        for step_name in STEPS:
            card = StepCard(
                steps_frame,
                step_name=step_name,
                label=STEP_NAMES[step_name],
                description=STEP_DESCRIPTIONS[step_name],
            )
            card.pack(fill="x", pady=2)
            self._cards[step_name] = card

        # 底部按钮区
        btn_frame = ttk.Frame(self, padding=(20, 5, 20, 15))
        btn_frame.pack(fill="x")

        # 日志导出按钮
        ttk.Button(
            btn_frame,
            text="📋 导出日志",
            command=self._export_log,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="📂 查看完整日志",
            command=self._open_log_viewer,
        ).pack(side="left")

        # 弹性空间
        ttk.Label(btn_frame, text="").pack(side="left", fill="x", expand=True)

        # 开始按钮
        self._start_btn = ttk.Button(
            btn_frame,
            text="▶ 开始安装",
            command=self._on_start_click,
            width=18,
        )
        self._start_btn.pack(side="right")

    def _connect_logger(self):
        """注册一个全局日志回调，路由到当前步骤的卡片。"""
        self.logger.on_gui_message(self._on_global_log)

    def _on_global_log(self, message, level):
        """将日志路由到当前步骤的卡片。"""
        if self._current_step and self._current_step in self._cards:
            self._cards[self._current_step].add_log(message, level)

    def set_current_step(self, step_name):
        self._current_step = step_name

    def set_start_callback(self, callback):
        self._start_callback = callback

    def _on_start_click(self):
        if self._start_callback:
            self._start_callback()

    def set_start_button_state(self, text, state="normal"):
        self._start_btn.configure(text=text, state=state)

    def set_card_status(self, step_name, status):
        if step_name in self._cards:
            self._cards[step_name].set_status(status)

    def set_card_progress(self, step_name, value):
        if step_name in self._cards:
            self._cards[step_name].set_progress(value)

    def reset_all_cards(self):
        """重置所有卡片到初始状态。"""
        for step_name, card in self._cards.items():
            card.set_status("idle")
            card.set_progress(0.0)

    def _on_log_line(self, step_name, message, level):
        """将日志行路由到对应的步骤卡片（按步骤名匹配）。"""
        if step_name in self._cards:
            self._cards[step_name].add_log(message, level)

    def _export_log(self):
        import shutil
        import os
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        dest = os.path.join(desktop, "claude-install-log.txt")
        try:
            shutil.copy2(self.logger.file_path, dest)
            self.logger.info(f"日志已导出到: {dest}")
        except Exception as e:
            self.logger.error(f"导出日志失败: {e}")

    def _open_log_viewer(self):
        from ui.log_viewer import LogViewer
        LogViewer(self.winfo_toplevel(), self.logger)
