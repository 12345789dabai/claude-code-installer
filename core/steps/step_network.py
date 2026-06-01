import socket
from core.config import URLS


def run(logger, on_progress):
    """检测网络连通性。"""
    logger.info("开始检测网络环境...")
    on_progress(0.1)

    targets = [
        ("storage.googleapis.com", "Google Cloud Storage（Claude Code 下载源）"),
        ("daheiai.com", "安装脚本源"),
        ("claude.ai", "Anthropic 官方"),
    ]

    results = []
    all_ok = True

    for i, (host, label) in enumerate(targets):
        try:
            socket.setdefaulttimeout(5)
            socket.gethostbyname(host)
            logger.success(f"✓ {label} ({host}) — 可达")
            results.append((host, True, ""))
        except OSError as e:
            logger.error(f"✗ {label} ({host}) — 不可达: {e}")
            results.append((host, False, str(e)))
            all_ok = False

        on_progress((i + 1) / len(targets))

    on_progress(1.0)

    # 也检测 443 端口连通性（gethostbyname 只验证 DNS）
    for host, ok, err in results:
        if ok:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                sock.connect((host, 443))
                sock.close()
            except OSError:
                logger.warning(f"  {host}:443 无法建立连接，可能被防火墙拦截")

    if all_ok:
        logger.success("网络环境检测通过")
    else:
        logger.error("部分网络目标不可达，可能影响安装")

    return all_ok
