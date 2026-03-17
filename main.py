"""Application entry point with non-locking log writes.

This version is designed for Windows + pythonw.exe launch:
- creates log/ before heavy imports
- writes one log file per run
- does not keep the log file handle open for the entire app lifetime
- releases logging handlers cleanly on exit
"""
from __future__ import annotations

import logging
import sys
import traceback
from datetime import datetime
from pathlib import Path


class AppendAndCloseFileHandler(logging.Handler):
    """Append to a file but do not keep the file handle open.

    Windows often prevents deleting/renaming a file while it is held open.
    The standard FileHandler keeps the stream open for the whole process
    lifetime. This handler opens the file only for each emit() call, writes,
    then closes immediately.
    """

    def __init__(self, filename: Path, encoding: str = "utf-8") -> None:
        super().__init__()
        self.filename = str(filename)
        self.encoding = encoding

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            with open(self.filename, "a", encoding=self.encoding) as f:
                f.write(msg + "\n")
        except Exception:
            self.handleError(record)


def _project_root() -> Path:
    return Path(__file__).resolve().parent


def _ensure_run_log() -> Path:
    root = _project_root()
    log_dir = root / "log"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir / f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"


def _write_bootstrap_line(log_file: Path, title: str) -> None:
    with log_file.open("a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat(sep=' ', timespec='seconds')}] {title}\n")


def _setup_basic_logging(log_file: Path) -> None:
    handlers = [AppendAndCloseFileHandler(log_file)]
    stdout = getattr(sys, "stdout", None)
    if stdout is not None:
        handlers.append(logging.StreamHandler(stdout))

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=handlers,
        force=True,
    )


def main() -> int:
    log_file = _ensure_run_log()
    _write_bootstrap_line(log_file, "Launcher entered main().")
    _setup_basic_logging(log_file)

    logger = logging.getLogger(__name__)
    logger.info("Project root = %s", _project_root())
    logger.info("Python = %s", sys.executable)

    try:
        from app.bootstrap import run_application
    except Exception:
        _write_bootstrap_line(log_file, "Failed while importing app.bootstrap.")
        with log_file.open("a", encoding="utf-8") as f:
            f.write(traceback.format_exc())
            if not traceback.format_exc().endswith("\n"):
                f.write("\n")
        logging.shutdown()
        raise

    try:
        logger.info("Starting application.")
        code = run_application()
        logger.info("Application exited with code %s", code)
        return int(code) if code is not None else 0
    except Exception:
        logger.exception("Unhandled exception during startup/runtime.")
        raise
    finally:
        logging.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())
