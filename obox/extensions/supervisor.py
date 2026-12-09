"""obox 侧的宿主进程管理与重启。"""

from __future__ import annotations

import json
import logging
import os
import sys
import uuid
from pathlib import Path
from typing import Any

from obox.qt import QObject, QProcess, QTimer, Signal

from ..core.ipc.server import IpcServer

LOGGER = logging.getLogger(__name__)

def _frozen() -> bool:
    if getattr(sys, "frozen", False) or "__compiled__" in globals():
        return True
    return not sys.executable.lower().endswith(("python.exe", "pythonw.exe"))


_IS_FROZEN = _frozen()


def _debug(message: str) -> None:
    path = os.environ.get("OBOX_DEBUG_LOG")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(message + "\n")
    except OSError:
        pass

_RESTART_DELAYS_MS = (500, 1000, 2000, 5000)


class Supervisor(QObject):
    """拉起宿主、握手、监控崩溃并指数退避重启。"""

    state_changed = Signal(str, str)
    extensions_ready = Signal(dict)

    def __init__(
        self,
        project_root: Path,
        bus: Any,
        extensions_root: Path | None = None,
        parent: QObject | None = None,
        data_dir: Path | None = None,
        dev_dirs: list[Path] | None = None,
        debug: bool = False,
        debug_port: int = 5678,
        debug_wait: bool = True,
        settings: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(parent)
        self._root = project_root
        self._bus = bus
        self._extensions_dir = extensions_root or project_root / "extensions"
        self._data_dir = data_dir or project_root / ".obox"
        self._storage_dir = self._data_dir / "storage"
        self._token = uuid.uuid4().hex
        self._pipe_name = f"obox-{uuid.uuid4().hex[:12]}"
        self._server: IpcServer | None = None
        self._process: QProcess | None = None
        self._restarts = 0
        self._stopping = False
        self._dev_dirs = [Path(path) for path in (dev_dirs or [])]
        self._debug = bool(debug)
        self._debug_port = int(debug_port)
        self._debug_wait = bool(debug_wait)
        self._settings = dict(settings or {})

    @property
    def pipe_name(self) -> str:
        return self._pipe_name

    def start(self) -> None:
        self._server = IpcServer(self._token, self)
        self._server.listen(self._pipe_name)
        self._bus.attach_transport(self._server)
        self._server.frame_received.connect(self._on_frame)
        self._server.client_disconnected.connect(self._on_client_disconnected)
        self._spawn()

    def restart(self) -> None:
        """扩展目录变化时重启宿主，触发重新激活与列表推送。"""
        self.stop()
        self._restarts = 0
        self.start()

    def set_settings(self, settings: dict[str, Any]) -> None:
        self._settings = dict(settings)
        self.restart()

    def set_dev_dirs(self, directories: list[Path]) -> None:
        """更新开发目录并重启宿主，让新增/移除立即生效。"""
        self._dev_dirs = [Path(path) for path in directories]
        self.restart()

    def stop(self) -> None:
        self._stopping = True
        if self._server is not None and self._server.connected:
            try:
                self._server.send({"type": "shutdown"})
            except Exception:
                pass
        if self._process is not None:
            self._process.terminate()
            if not self._process.waitForFinished(2000):
                self._process.kill()
                self._process.waitForFinished(2000)
            self._process = None
        if self._server is not None:
            self._server.close()
            self._server = None

    def invoke_command(self, command_id: str) -> None:
        if self._server is not None and self._server.connected:
            self._server.send({"type": "command", "command": command_id})

    def _spawn(self) -> None:
        process = QProcess(self)
        program = sys.executable
        if _IS_FROZEN:
            candidate = self._root / "obox.exe"
            if candidate.is_file():
                program = str(candidate)
        process.setProgram(program)
        host_prefix = ["--extension-host"] if _IS_FROZEN else ["-m", "obox.extensions.host"]
        host_args = [
            *host_prefix,
            "--pipe",
            self._pipe_name,
            "--token",
            self._token,
            "--extensions-dir",
            str(self._extensions_dir),
            "--system-dir",
            str(self._root / "extensions"),
            "--install-dir",
            str(self._data_dir / "extensions"),
            "--storage-dir",
            str(self._storage_dir),
        ]
        for directory in self._dev_dirs:
            host_args.extend(["--dev-dir", str(directory)])
        host_args.extend(["--settings", json.dumps(self._settings, ensure_ascii=False)])
        if self._debug:
            host_args.extend(["--debug", "--debug-port", str(self._debug_port)])
            if not self._debug_wait:
                host_args.append("--no-debug-wait")
        process.setArguments(host_args)
        _debug(f"spawn frozen={_IS_FROZEN} cmd={program} args={process.arguments()}")
        LOGGER.info(
            "宿主启动：program=%s 系统扩展=%s 用户扩展=%s",
            program,
            self._root / "extensions",
            self._data_dir / "extensions",
        )
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        process.errorOccurred.connect(self._on_process_error)
        process.readyReadStandardOutput.connect(lambda: self._drain(process))
        process.finished.connect(self._on_finished)
        self._process = process
        process.start()
        self.state_changed.emit("starting", "正在启动扩展宿主")

    def _on_process_error(self, error: Any) -> None:
        _debug(f"process error {error}")
        LOGGER.error("宿主进程错误：%s", error)

    def _drain(self, process: QProcess) -> None:
        text = bytes(process.readAllStandardOutput()).decode("utf-8", "replace").strip()
        if text:
            _debug(f"[host] {text}")
            LOGGER.info("[host] %s", text)
            print(f"[host] {text}", file=sys.stderr)

    def _on_frame(self, frame: dict[str, Any]) -> None:
        if "type" not in frame:
            self._bus.receive(frame)
            return
        if frame["type"] == "status":
            self._restarts = 0
            self.state_changed.emit("ready", "扩展宿主已就绪")
            self.extensions_ready.emit(frame)

    def _on_client_disconnected(self) -> None:
        if not self._stopping:
            self.state_changed.emit("disconnected", "扩展宿主连接断开")

    def _on_finished(self, code: int, status: Any) -> None:
        if self._stopping:
            return
        delay = _RESTART_DELAYS_MS[min(self._restarts, len(_RESTART_DELAYS_MS) - 1)]
        self._restarts += 1
        _debug(f"host finished code={code} status={status}")
        LOGGER.warning("宿主退出：code=%s status=%s", code, status)
        self.state_changed.emit("restarting", f"扩展宿主退出（{code}），{delay} 毫秒后重启")
        QTimer.singleShot(delay, self._spawn)