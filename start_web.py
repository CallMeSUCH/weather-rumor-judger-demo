"""Start the local web UI and open the browser only after the server is ready."""
from __future__ import annotations

import json
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from server import Handler, WEB  # noqa: E402


def wait_until_ready(url: str, timeout: float = 15.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    return False


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    if not (WEB / "index.html").exists():
        print(f"找不到网页文件：{WEB / 'index.html'}")
        return 1

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    port_busy = False
    try:
        sock.bind(("127.0.0.1", port))
    except OSError:
        port_busy = True
    finally:
        sock.close()

    url = f"http://127.0.0.1:{port}/"
    if port_busy:
        # 已经启动过时，直接打开现有页面；不要误报“启动失败”。
        try:
            with urllib.request.urlopen(url + "api/health", timeout=2) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("ok") and data.get("service") == "meteorology-term-checker":
                print(f"已有本地服务在运行：{url}")
                webbrowser.open(url)
                return 0
        except Exception:
            pass
        print(f"端口 {port} 已被其他程序占用，请关闭占用该端口的程序后重试。")
        return 1

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if not wait_until_ready(url + "api/health"):
        print("服务器启动失败，请检查 Python 环境和端口占用。")
        server.shutdown()
        return 1

    print("=" * 60)
    print("气象信息判别器 · 本地完整版")
    print(f"网页：{url}")
    print(f"API ：{url}api/health")
    print("浏览器已打开；关闭此窗口即可停止服务。")
    print("=" * 60)
    webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
