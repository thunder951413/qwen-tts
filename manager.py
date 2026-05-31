#!/usr/bin/env python3
"""Web control panel for the local Qwen3 TTS service."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "web"
RUNTIME_DIR = ROOT_DIR / ".runtime"
PID_FILE = RUNTIME_DIR / "tts-service.pid"
CONFIG_FILE = RUNTIME_DIR / "config.json"
LOG_FILE = RUNTIME_DIR / "tts-service.log"
SERVER_FILE = ROOT_DIR / "server.py"

DEFAULT_CONFIG: dict[str, Any] = {
    "host": "127.0.0.1",
    "port": 8000,
    "region": "cn",
    "base_url": "",
}

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
}


class ManagerError(Exception):
    def __init__(self, status: int, message: str, details: Any | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details


def ensure_runtime() -> None:
    RUNTIME_DIR.mkdir(exist_ok=True)


def read_json_file(path: Path, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text("utf-8"))
        return data if isinstance(data, dict) else dict(fallback)
    except FileNotFoundError:
        return dict(fallback)
    except json.JSONDecodeError:
        return dict(fallback)


def write_json_file(path: Path, data: dict[str, Any]) -> None:
    ensure_runtime()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")


def normalize_config(data: dict[str, Any]) -> dict[str, Any]:
    config = dict(DEFAULT_CONFIG)
    config.update(read_json_file(CONFIG_FILE, DEFAULT_CONFIG))
    for key in ("host", "region", "base_url"):
        value = data.get(key)
        if isinstance(value, str):
            config[key] = value.strip()

    port = data.get("port")
    if port is not None:
        try:
            port_int = int(port)
        except (TypeError, ValueError) as exc:
            raise ManagerError(HTTPStatus.BAD_REQUEST, "`port` must be a number.") from exc
        if not 1 <= port_int <= 65535:
            raise ManagerError(HTTPStatus.BAD_REQUEST, "`port` must be between 1 and 65535.")
        config["port"] = port_int

    if not config["host"]:
        config["host"] = DEFAULT_CONFIG["host"]
    if not config["region"]:
        config["region"] = DEFAULT_CONFIG["region"]
    return config


def pid_from_file() -> int | None:
    try:
        raw = PID_FILE.read_text("utf-8").strip()
        return int(raw) if raw else None
    except (FileNotFoundError, ValueError):
        return None


def is_pid_running(pid: int | None) -> bool:
    if not pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def service_url(config: dict[str, Any]) -> str:
    return f"http://{config['host']}:{config['port']}"


def health_check(config: dict[str, Any]) -> dict[str, Any]:
    url = f"{service_url(config)}/health"
    try:
        with urllib.request.urlopen(url, timeout=1.5) as response:
            body = response.read().decode("utf-8")
            return {"reachable": True, "response": json.loads(body)}
    except Exception as exc:
        return {"reachable": False, "error": str(exc)}


def current_status() -> dict[str, Any]:
    config = read_json_file(CONFIG_FILE, DEFAULT_CONFIG)
    config = normalize_config(config)
    pid = pid_from_file()
    process_alive = is_pid_running(pid)
    if not process_alive and PID_FILE.exists():
        PID_FILE.unlink(missing_ok=True)
        pid = None
    health = health_check(config) if process_alive else {"reachable": False}
    return {
        "running": bool(process_alive and health["reachable"]),
        "process_alive": process_alive,
        "pid": pid,
        "url": service_url(config),
        "config": config,
        "health": health,
        "log_file": str(LOG_FILE),
    }


def start_service(data: dict[str, Any]) -> dict[str, Any]:
    ensure_runtime()
    status = current_status()
    if status["running"]:
        return status

    api_key = data.get("api_key")
    if not isinstance(api_key, str) or not api_key.strip():
        env_key = os.getenv("DASHSCOPE_API_KEY", "")
        if not env_key:
            raise ManagerError(HTTPStatus.BAD_REQUEST, "请填写 DashScope API Key，或先设置 DASHSCOPE_API_KEY。")

    config = normalize_config(data)
    write_json_file(CONFIG_FILE, config)

    env = os.environ.copy()
    if isinstance(api_key, str) and api_key.strip():
        env["DASHSCOPE_API_KEY"] = api_key.strip()
    env["HOST"] = config["host"]
    env["PORT"] = str(config["port"])
    env["DASHSCOPE_REGION"] = config["region"]
    if config.get("base_url"):
        env["DASHSCOPE_BASE_URL"] = str(config["base_url"])
    else:
        env.pop("DASHSCOPE_BASE_URL", None)
    env.setdefault("PYTHONPYCACHEPREFIX", str(RUNTIME_DIR / "pycache"))

    log = LOG_FILE.open("ab")
    process = subprocess.Popen(
        [sys.executable, str(SERVER_FILE)],
        cwd=str(ROOT_DIR),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    PID_FILE.write_text(str(process.pid), "utf-8")

    deadline = time.time() + 4
    while time.time() < deadline:
        status = current_status()
        if status["health"]["reachable"]:
            return status
        if process.poll() is not None:
            break
        time.sleep(0.2)

    status = current_status()
    if not status["running"]:
        details = tail_log()
        raise ManagerError(HTTPStatus.BAD_GATEWAY, "TTS 服务启动失败。", details)
    return status


def restart_service(data: dict[str, Any]) -> dict[str, Any]:
    stop_service()
    return start_service(data)


def stop_service() -> dict[str, Any]:
    pid = pid_from_file()
    if not pid or not is_pid_running(pid):
        PID_FILE.unlink(missing_ok=True)
        return current_status()

    config = read_json_file(CONFIG_FILE, DEFAULT_CONFIG)
    config = normalize_config(config)
    try:
        request = urllib.request.Request(f"{service_url(config)}/admin/shutdown", data=b"{}", method="POST")
        urllib.request.urlopen(request, timeout=1.5).read()
    except Exception:
        pass

    deadline = time.time() + 4
    while time.time() < deadline:
        if not health_check(config)["reachable"]:
            PID_FILE.unlink(missing_ok=True)
            return current_status()
        time.sleep(0.2)

    try:
        os.killpg(pid, signal.SIGTERM)
    except ProcessLookupError:
        PID_FILE.unlink(missing_ok=True)
        return current_status()
    except PermissionError as exc:
        raise ManagerError(HTTPStatus.FORBIDDEN, "没有权限关闭该服务进程。") from exc

    deadline = time.time() + 4
    while time.time() < deadline:
        if not is_pid_running(pid):
            PID_FILE.unlink(missing_ok=True)
            return current_status()
        time.sleep(0.2)

    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    PID_FILE.unlink(missing_ok=True)
    return current_status()


def tail_log(limit: int = 12000) -> str:
    try:
        data = LOG_FILE.read_bytes()
    except FileNotFoundError:
        return ""
    return data[-limit:].decode("utf-8", errors="replace")


def parse_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ManagerError(HTTPStatus.BAD_REQUEST, "请求内容不是有效 JSON。") from exc
    if not isinstance(data, dict):
        raise ManagerError(HTTPStatus.BAD_REQUEST, "请求内容必须是 JSON 对象。")
    return data


class ManagerHandler(BaseHTTPRequestHandler):
    server_version = "QwenTtsManager/1.0"

    def do_GET(self) -> None:
        try:
            path = urlparse(self.path).path
            if path == "/api/status":
                self.write_json(current_status())
                return
            if path == "/api/logs":
                self.write_json({"log": tail_log()})
                return
            self.serve_static(path)
        except ManagerError as exc:
            self.write_json({"error": exc.message, "details": exc.details}, exc.status)
        except Exception as exc:
            traceback.print_exc()
            self.write_json({"error": "控制台发生内部错误。", "details": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        try:
            path = urlparse(self.path).path
            data = parse_json_body(self)
            if path == "/api/start":
                self.write_json(start_service(data))
                return
            if path == "/api/restart":
                self.write_json(restart_service(data))
                return
            if path == "/api/stop":
                self.write_json(stop_service())
                return
            if path == "/api/config":
                config = normalize_config(data)
                write_json_file(CONFIG_FILE, config)
                self.write_json({"config": config})
                return
            self.write_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
        except ManagerError as exc:
            self.write_json({"error": exc.message, "details": exc.details}, exc.status)
        except Exception as exc:
            traceback.print_exc()
            self.write_json({"error": "控制台发生内部错误。", "details": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def serve_static(self, path: str) -> None:
        if path in {"", "/"}:
            path = "/index.html"
        safe_path = Path(path.lstrip("/"))
        target = (WEB_DIR / safe_path).resolve()
        if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
            self.write_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
            return

        body = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", CONTENT_TYPES.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def write_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.log_date_time_string(), fmt % args))


def main() -> None:
    ensure_runtime()
    host = os.getenv("MANAGER_HOST", "127.0.0.1")
    port = int(os.getenv("MANAGER_PORT", "7860"))
    server = ThreadingHTTPServer((host, port), ManagerHandler)
    print(f"Qwen3 TTS 控制台已启动: http://{host}:{port}")
    print("关闭浏览器页面不会影响已启动的 TTS 服务。按 Ctrl+C 只会关闭控制台。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n控制台已关闭。")


if __name__ == "__main__":
    main()
