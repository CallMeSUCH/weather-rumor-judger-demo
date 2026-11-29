"""Desktop launcher for the packaged Weather Information Judger demo.

Starts the local Python backend, opens the web UI, and keeps a small control
window alive so the user can reopen the page or stop the service.
"""
from __future__ import annotations

import json
import os
import socket
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

APP_NAME = "气象信息判别器"
APP_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "WeatherRumorJudger"
APP_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = APP_DIR / "launcher.log"
RUNTIME_PATH = APP_DIR / "runtime.json"


def bundle_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return Path(__file__).resolve().parent


def log(message: str):
    try:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(time.strftime("[%Y-%m-%d %H:%M:%S] ") + message + "\n")
    except Exception:
        pass


def free_port() -> int:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = int(sock.getsockname()[1])
    sock.close()
    return port


def main():
    root = bundle_root()
    # server.py uses absolute imports such as "from adapters import ...".
    sys.path.insert(0, str(root / "backend"))
    sys.path.insert(0, str(root))

    try:
        from http.server import ThreadingHTTPServer
        from backend.server import Handler, WEB

        if not (WEB / "index.html").exists():
            raise RuntimeError(f"找不到网页文件：{WEB / 'index.html'}")

        port = int(os.environ.get("WEATHER_JUDGER_PORT", "0")) or free_port()
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{port}/"
        RUNTIME_PATH.write_text(json.dumps({
            "url": url,
            "pid": os.getpid(),
            "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        log(f"started {url}")
    except Exception:
        log("startup failed:\n" + traceback.format_exc())
        try:
            import tkinter.messagebox as messagebox
            from tkinter import Tk
            r = Tk()
            r.withdraw()
            messagebox.showerror(APP_NAME, "启动失败，请查看日志：\n" + str(LOG_PATH))
            r.destroy()
        except Exception:
            pass
        raise

    import tkinter as tk
    from tkinter import messagebox

    win = tk.Tk()
    win.title(APP_NAME)
    win.geometry("420x190")
    win.resizable(False, False)
    win.configure(bg="#f7f9fb")

    tk.Label(win, text=APP_NAME, font=("Microsoft YaHei UI", 16, "bold"),
             bg="#f7f9fb", fg="#0b0c0c").pack(pady=(18, 4))
    tk.Label(win, text="本地服务已启动，正在打开网页…", font=("Microsoft YaHei UI", 10),
             bg="#f7f9fb", fg="#505a5f").pack()
    url_label = tk.Label(win, text=url, font=("Consolas", 9), bg="#f7f9fb", fg="#0f766e")
    url_label.pack(pady=4)

    row = tk.Frame(win, bg="#f7f9fb")
    row.pack(pady=12)

    def open_page(auto=False):
        webbrowser.open(url)
        if auto:
            # 让浏览器拿到焦点，避免用户把 Ctrl+V 粘贴到控制窗口。
            win.after(700, win.iconify)

    def quit_app():
        if messagebox.askokcancel(APP_NAME, "停止本地服务并退出？"):
            try:
                server.shutdown()
                server.server_close()
            except Exception:
                pass
            try:
                RUNTIME_PATH.unlink(missing_ok=True)
            except Exception:
                pass
            win.destroy()

    tk.Button(row, text="打开网页", width=14, command=open_page).pack(side="left", padx=6)
    tk.Button(row, text="退出", width=10, command=quit_app).pack(side="left", padx=6)
    tk.Label(win, text="在网页中按 Ctrl+V 可粘贴截图；浏览器未置前时请点任务栏浏览器。",
             font=("Microsoft YaHei UI", 8), bg="#f7f9fb", fg="#6b7280").pack(pady=(0, 8))

    win.protocol("WM_DELETE_WINDOW", quit_app)
    win.after(250, lambda: open_page(True))
    win.mainloop()


if __name__ == "__main__":
    main()
