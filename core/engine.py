import threading

from core.config import STEPS, STEP_NAMES, STEP_DESCRIPTIONS
from core.steps import (
    step_network,
    step_git,
    step_cc,
    step_path,
    step_ccswitch,
    step_onboarding,
    step_verify,
)

# 步骤名称到模块的映射
_STEP_MODULES = {
    "network": step_network,
    "git": step_git,
    "claude_code": step_cc,
    "path": step_path,
    "ccswitch": step_ccswitch,
    "onboarding": step_onboarding,
    "verify": step_verify,
}


class InstallEngine:
    """安装引擎：按顺序执行所有步骤，支持暂停/重试/跳过。"""

    # 步骤状态常量
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    PAUSED = "paused"

    def __init__(self, logger):
        self.logger = logger
        self._step_states = {s: self.IDLE for s in STEPS}
        self._step_progress = {s: 0.0 for s in STEPS}
        self._running = False
        self._paused = False
        self._pause_event = threading.Event()
        self._pause_event.set()  # 默认不暂停
        self._current_step = None
        self._current_action = None  # "retry", "skip", None
        self._action_event = threading.Event()
        self._thread = None

        # 回调
        self._on_step_change = None
        self._on_progress = None
        self._on_error = None
        self._on_finished = None

    @property
    def is_running(self):
        return self._running

    @property
    def current_step(self):
        return self._current_step

    @property
    def step_states(self):
        return dict(self._step_states)

    @property
    def step_progress(self):
        return dict(self._step_progress)

    def on_step_change(self, callback):
        self._on_step_change = callback

    def on_progress(self, callback):
        self._on_progress = callback

    def on_error(self, callback):
        self._on_error = callback

    def on_finished(self, callback):
        self._on_finished = callback

    def start(self):
        """开始安装（在后台线程中执行）。"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run_all, daemon=True)
        self._thread.start()

    def stop(self):
        """停止安装。"""
        self._running = False
        self._pause_event.set()
        self._action_event.set()

    def pause(self):
        """暂停当前步骤。"""
        if self._running and not self._paused:
            self._paused = True
            self._pause_event.clear()

    def resume(self):
        """恢复执行。"""
        if self._paused:
            self._paused = False
            self._pause_event.set()

    def retry_step(self):
        """重试当前失败的步骤。"""
        self._current_action = "retry"
        self._pause_event.set()
        self._action_event.set()

    def skip_step(self):
        """跳过当前失败的步骤。"""
        self._current_action = "skip"
        self._pause_event.set()
        self._action_event.set()

    def _report_progress(self, step_name, value):
        self._step_progress[step_name] = value
        if self._on_progress:
            self._on_progress(step_name, value)

    def _run_all(self):
        for step_name in STEPS:
            if not self._running:
                break

            self._current_step = step_name
            step_module = _STEP_MODULES[step_name]
            step_label = STEP_NAMES[step_name]

            self.logger.info(f"\n{'='*40}")
            self.logger.info(f"步骤: {step_label}")
            self.logger.info(f"{'='*40}")

            self._step_states[step_name] = self.RUNNING
            if self._on_step_change:
                self._on_step_change(step_name, self.RUNNING)

            while self._running:
                # 重置操作标志
                self._current_action = None
                self._action_event.clear()

                # 执行步骤
                try:
                    result = step_module.run(
                        logger=self.logger,
                        on_progress=lambda v, _sn=step_name: self._report_progress(_sn, v),
                    )
                except Exception as e:
                    self.logger.error(f"步骤异常: {e}")
                    import traceback
                    self.logger.debug(traceback.format_exc())
                    result = False

                if result:
                    self._step_states[step_name] = self.SUCCESS
                    self._report_progress(step_name, 1.0)
                    if self._on_step_change:
                        self._on_step_change(step_name, self.SUCCESS)
                    break
                else:
                    self._step_states[step_name] = self.FAILED
                    if self._on_step_change:
                        self._on_step_change(step_name, self.FAILED)

                    # 通知错误回调
                    if self._on_error:
                        self._on_error(step_name, step_label, STEP_DESCRIPTIONS.get(step_name, ""))

                    # 等待用户操作（重试或跳过）
                    self._pause_event.clear()
                    self._action_event.wait()

                    if self._current_action == "retry":
                        self.logger.info(f"重试步骤: {step_label}")
                        self._step_states[step_name] = self.RUNNING
                        self._report_progress(step_name, 0)
                        if self._on_step_change:
                            self._on_step_change(step_name, self.RUNNING)
                        continue
                    elif self._current_action == "skip":
                        self.logger.warning(f"跳过步骤: {step_label}")
                        self._step_states[step_name] = self.SKIPPED
                        if self._on_step_change:
                            self._on_step_change(step_name, self.SKIPPED)
                        break
                    else:
                        # 安装被取消
                        self._running = False
                        break

        self._running = False
        self._current_step = None
        if self._on_finished:
            self._on_finished()
