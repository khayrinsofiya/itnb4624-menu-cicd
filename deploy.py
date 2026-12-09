"""Idempotently provision and start the menu application on a local machine."""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".runtime"
CONFIG = RUNTIME / "config.json"
PID = RUNTIME / "app.pid"
LOG = RUNTIME / "app.log"
LOCAL_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
DEFAULT_PORT = 8765


def health(port):
    try:
        with LOCAL_OPENER.open(f"http://127.0.0.1:{port}/health", timeout=0.5) as response:
            return json.load(response) == {"app": "itnb4624-menu", "status": "ok"}
    except (OSError, ValueError, urllib.error.URLError):
        return False


def port_busy(port):
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", port)) == 0


def write_config(current, desired):
    if current != desired:
        temp = CONFIG.with_suffix(".tmp")
        temp.write_text(json.dumps(desired, indent=2) + "\n", encoding="utf-8")
        temp.replace(CONFIG)


def deploy():
    if sys.version_info < (3, 10):
        raise RuntimeError("Python 3.10+ is required. Install it, then rerun deploy.py.")
    for filename in ("menu_app.py", "index.html"):
        if not (ROOT / filename).is_file():
            raise RuntimeError(f"{filename} is missing; use a complete project folder.")
    requested_port = os.environ.get("MENU_APP_PORT")
    try:
        port = int(requested_port) if requested_port is not None else DEFAULT_PORT
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError as exc:
        raise RuntimeError("MENU_APP_PORT must be an integer from 1 to 65535") from exc
    RUNTIME.mkdir(parents=True, exist_ok=True)
    try:
        current = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        current = None
    # A previous automatic fallback is still the desired running instance.
    if requested_port is None and isinstance(current, dict):
        previous_port = current.get("port")
        if type(previous_port) is int and DEFAULT_PORT <= previous_port <= DEFAULT_PORT + 20 and health(previous_port):
            write_config(current, {"host": "127.0.0.1", "port": previous_port})
            print(f"Already running: http://127.0.0.1:{previous_port}")
            return
    if health(port):
        write_config(current, {"host": "127.0.0.1", "port": port})
        print(f"Already running: http://127.0.0.1:{port}")
        return
    if port_busy(port):
        if requested_port is not None:
            raise RuntimeError(f"Port {port} is in use. Choose another MENU_APP_PORT.")
        for candidate in range(DEFAULT_PORT + 1, DEFAULT_PORT + 21):
            if not port_busy(candidate):
                port = candidate
                print(f"Port {DEFAULT_PORT} is busy; using port {port} instead.")
                break
        else:
            raise RuntimeError(f"Ports {DEFAULT_PORT}–{DEFAULT_PORT + 20} are busy. Set MENU_APP_PORT to a free port.")
    desired = {"host": "127.0.0.1", "port": port}
    write_config(current, desired)
    with LOG.open("ab") as log:
        # POSIX session creation is not supported by Windows PowerShell.
        process_options = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
                           if os.name == "nt" else {"start_new_session": True})
        process = subprocess.Popen([sys.executable, str(ROOT / "menu_app.py"), str(CONFIG)],
                                   cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, **process_options)
    PID.write_text(str(process.pid) + "\n", encoding="ascii")
    for _ in range(40):
        if health(port):
            print(f"Deployed: http://127.0.0.1:{port} (PID {process.pid})")
            return
        if process.poll() is not None:
            raise RuntimeError(f"Application exited early; inspect {LOG}")
        time.sleep(0.1)
    raise RuntimeError(f"Health check timed out; inspect {LOG}")


if __name__ == "__main__":
    try:
        deploy()
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Deployment failed: {exc}", file=sys.stderr)
        sys.exit(1)
