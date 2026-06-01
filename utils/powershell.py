import subprocess
import threading


def run_powershell(
    command,
    logger=None,
    timeout=None,
    on_output=None,
):
    """运行 PowerShell 命令，实时捕获输出。

    Args:
        command: PowerShell 命令字符串
        logger: Logger 实例
        timeout: 超时秒数
        on_output: 每行输出的回调函数

    Returns:
        (returncode, stdout_lines)
    """
    full_cmd = [
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy", "Bypass",
        "-Command",
        command,
    ]

    if logger:
        logger.info(f"执行: {command[:120]}{'...' if len(command) > 120 else ''}")

    process = subprocess.Popen(
        full_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=subprocess.CREATE_NO_WINDOW,
    )

    lines = []
    event = threading.Event()

    def reader():
        try:
            for line in process.stdout:
                line = line.rstrip("\r\n")
                lines.append(line)
                if on_output:
                    on_output(line)
                if logger:
                    logger.info(f"  {line}")
        except (ValueError, OSError):
            pass
        finally:
            event.set()

    t = threading.Thread(target=reader, daemon=True)
    t.start()

    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        if logger:
            logger.error(f"命令超时 ({timeout}s)")
        return -1, lines

    event.wait(timeout=5)
    return process.returncode, lines


def run_powershell_silent(command, timeout=120):
    """静默运行 PowerShell，仅返回状态码。"""
    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy", "Bypass",
                "-Command",
                command,
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.returncode, result.stdout.strip()
    except subprocess.TimeoutExpired:
        return -1, ""
    except FileNotFoundError:
        return -2, ""
