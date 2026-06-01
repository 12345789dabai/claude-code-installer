"""Claude Code 自动安装工具 - 入口"""

import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.app import App
from utils.logger import Logger


def main():
    logger = Logger()
    logger.info(f"启动 Claude Code 自动安装工具 v1.0.0")
    logger.info(f"系统: Windows {sys.getwindowsversion().major}.{sys.getwindowsversion().minor}")
    logger.info(f"用户目录: {os.path.expanduser('~')}")

    app = App(logger=logger)
    app.mainloop()


if __name__ == "__main__":
    main()
