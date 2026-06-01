import tkinter as tk
from tkinter import ttk, messagebox

from core.config import APP_NAME, APP_VERSION
from core.engine import InstallEngine
from ui.main_page import MainPage
from ui.error_dialog import ErrorDialog
from utils.logger import Logger


class App(tk.Tk):
    """主应用程序窗口。"""

    def __init__(self, logger=None):
        super().__init__()
        self.logger = logger or Logger()
        self.engine = InstallEngine(self.logger)
        self._main_page = None

        self._setup_window()
        self._build_ui()
        self._connect_engine()

    def _setup_window(self):
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("680x620")
        self.minsize(640, 560)
        self.resizable(True, True)

        # 居中
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - 680) // 2
        y = (sh - 620) // 2
        self.geometry(f"+{x}+{y}")

        # 图标（使用系统默认）
        try:
            self.iconbitmap(default="")
        except Exception:
            pass

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        # 主页面
        self._main_page = MainPage(self, self.logger)
        self._main_page.pack(fill="both", expand=True)
        self._main_page.set_start_callback(self._on_start)

    def _connect_engine(self):
        engine = self.engine

        engine.on_step_change(lambda sn, st: self._on_step_change(sn, st))
        engine.on_progress(lambda sn, val: self._on_progress(sn, val))
        engine.on_error(lambda sn, label, desc: self._on_error(sn, label, desc))
        engine.on_finished(lambda: self._on_finished())

    def _on_start(self):
        """点击「开始安装」按钮。"""
        if self.engine.is_running:
            # 正在运行中，询问是否停止
            result = messagebox.askyesno("确认", "安装正在运行，确定要停止吗？")
            if result:
                self.engine.stop()
                self._main_page.set_start_button_state("▶ 开始安装", "normal")
                self._main_page.reset_all_cards()
                self.logger.warning("安装已手动停止")
            return

        self._main_page.reset_all_cards()
        self._main_page.set_start_button_state("⏹ 安装中...", "disabled")
        self.logger.info("=" * 40)
        self.logger.info("开始安装 Claude Code")
        self.logger.info("=" * 40)
        self.engine.start()

    def _on_step_change(self, step_name, status):
        self._main_page.set_card_status(step_name, status)
        self._main_page.set_current_step(step_name if status == "running" else None)

    def _on_progress(self, step_name, value):
        self._main_page.set_card_progress(step_name, value)

    def _on_error(self, step_name, label, description):
        """某一步出错时，弹出对话框让用户选择。"""
        dialog = ErrorDialog(self, label, description)
        action = dialog.wait_result()

        if action == "retry":
            self.engine.retry_step()
        elif action == "skip":
            self.engine.skip_step()
        else:  # cancel
            self.engine.stop()
            self._main_page.set_start_button_state("▶ 开始安装", "normal")
            self.logger.warning("安装已取消")

    def _on_finished(self):
        self._main_page.set_start_button_state("▶ 重新安装", "normal")

        # 汇总状态
        states = self.engine.step_states
        success = sum(1 for s in states.values() if s == "success")
        skipped = sum(1 for s in states.values() if s == "skipped")
        failed = sum(1 for s in states.values() if s == "failed")
        total = len(states)

        if failed > 0:
            messagebox.showwarning(
                "安装完成",
                f"安装完成（{success}/{total} 项成功）\n"
                f"{failed} 项失败，{skipped} 项跳过\n"
                f"详情请查看各步骤日志。",
            )
        else:
            messagebox.showinfo(
                "安装完成",
                f"所有组件安装完成！\n"
                f"✓ {success} 项成功"
                + (f"，{skipped} 项跳过" if skipped else "")
                + "\n\n现在可以打开终端输入「claude」开始使用！",
            )

    def _on_close(self):
        """窗口关闭确认。"""
        if self.engine.is_running:
            result = messagebox.askyesno("确认退出", "安装正在进行中，确定要退出吗？")
            if not result:
                return
            self.engine.stop()
        self.logger.close()
        self.destroy()
