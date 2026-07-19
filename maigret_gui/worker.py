"""Background worker that drives Maigret's async search engine from a QThread.

Maigret's `maigret()` coroutine is imported directly (not shelled out to via
subprocess), so we get structured per-site results as they arrive instead of
parsing CLI output.
"""

from __future__ import annotations

import asyncio
import logging
import os
import threading
from dataclasses import dataclass
from typing import List, Optional

from PyQt6.QtCore import QThread, pyqtSignal


@dataclass(frozen=True)
class SearchConfig:
    usernames: List[str]
    site_mode: str
    custom_site_limit: int
    tags: List[str]
    excluded_tags: List[str]
    timeout: int
    parse_profile_pages: bool
    max_connections: int = 50


class _GuiQueryNotify:
    """Drop-in replacement for maigret's QueryNotifyPrint.

    Instead of writing to stdout, every per-site result is forwarded to the
    worker thread, which re-emits it as a Qt signal for the UI thread.
    """

    def __init__(self, worker: "MaigretSearchWorker"):
        self.worker = worker
        self.result = None

    def start(self, message=None, id_type="username"):
        pass

    def update(self, result, is_similar: bool = False):
        self.worker._done += 1
        self.worker.progress.emit(self.worker._done, self.worker._total)

        payload = {
            "username": getattr(result, "username", ""),
            "site_name": getattr(result, "site_name", ""),
            "status": str(getattr(result, "status", "")),
            "url": getattr(result, "site_url_user", "") or "",
            "is_similar": is_similar,
            "error": str(result.error) if getattr(result, "error", None) else None,
            "ids_data": getattr(result, "ids_data", None) or {},
        }
        self.worker.result_ready.emit(payload)
        return None

    def finish(self, message=None):
        pass

    def warning(self, *a, **k):
        pass

    def info(self, *a, **k):
        pass

    def success(self, *a, **k):
        pass


class MaigretSearchWorker(QThread):
    """Runs a Maigret search for one or more usernames on a background thread."""

    # (done, total)
    progress = pyqtSignal(int, int)
    # per-site result dict, see _GuiQueryNotify.update
    result_ready = pyqtSignal(dict)
    # full {username: {site_name: SiteResult}} once everything completes
    finished_ok = pyqtSignal(dict)
    # error message string
    failed = pyqtSignal(str)
    # emitted once the site database is loaded and total work is known
    started = pyqtSignal(int)

    # Backward-compatible signals used by the existing UI.
    progress_changed = pyqtSignal(int, int, str)
    site_result = pyqtSignal(dict)
    database_loaded = pyqtSignal(int)
    username_started = pyqtSignal(str, int)
    message = pyqtSignal(str, str)
    completed = pyqtSignal()

    def __init__(
        self,
        usernames: List[str] | None = None,
        top_sites: int = 500,
        all_sites: bool = False,
        tags: Optional[List[str]] = None,
        timeout: int = 10,
        max_connections: int = 50,
        parse_pages: bool = False,
        parent=None,
        **kwargs,
    ):
        super().__init__(parent)

        if usernames is not None and not isinstance(usernames, list) and hasattr(usernames, "usernames"):
            config = usernames
            usernames = getattr(config, "usernames", [])
            top_sites = 10**9 if getattr(config, "site_mode", "top_500") == "all" else getattr(config, "custom_site_limit", top_sites)
            all_sites = getattr(config, "site_mode", "top_500") == "all"
            tags = getattr(config, "tags", tags) or []
            timeout = getattr(config, "timeout", timeout)
            max_connections = getattr(config, "max_connections", max_connections)
            parse_pages = getattr(config, "parse_profile_pages", parse_pages)

        self.usernames = usernames or []
        self.top_sites = top_sites
        self.all_sites = all_sites
        self.tags = tags or []
        self.timeout = timeout
        self.max_connections = max_connections
        self.parse_pages = parse_pages

        self._stop_event = threading.Event()
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._task: Optional[asyncio.Task] = None
        self._done = 0
        self._total = 0

    def cancel(self):
        self.request_stop()

    def request_stop(self):
        """Ask the running search to cancel as soon as possible."""
        self._stop_event.set()
        if self._loop is not None and self._task is not None:
            self._loop.call_soon_threadsafe(self._task.cancel)

    def run(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._task = self._loop.create_task(self._run_search())
            self._loop.run_until_complete(self._task)
        except asyncio.CancelledError:
            pass
        except Exception as exc:  # surfaced to the UI thread
            self.failed.emit(str(exc))
        finally:
            self._loop.close()

    async def _run_search(self):
        import maigret
        from maigret.checking import maigret as run_maigret_search
        from maigret.sites import MaigretDatabase

        db_path = os.path.join(os.path.dirname(maigret.__file__), "resources", "data.json")
        db = MaigretDatabase().load_from_file(db_path)

        top = 10**9 if self.all_sites else self.top_sites
        site_dict = db.ranked_sites_dict(top=top, tags=self.tags)

        self._total = len(site_dict) * max(len(self.usernames), 1)
        self._done = 0
        self.started.emit(self._total)
        self.database_loaded.emit(len(db.sites))

        logger = logging.getLogger("maigret_gui.search")
        logger.addHandler(logging.NullHandler())

        notify = _GuiQueryNotify(self)

        all_results = {}
        for username in self.usernames:
            if self._stop_event.is_set():
                break
            self.username_started.emit(username, len(site_dict))
            user_results = await run_maigret_search(
                username=username,
                site_dict=site_dict,
                logger=logger,
                query_notify=notify,
                timeout=self.timeout,
                is_parsing_enabled=self.parse_pages,
                max_connections=self.max_connections,
                no_progressbar=True,
            )

            if self._stop_event.is_set():
                break

            all_results[username] = user_results

        self.finished_ok.emit(all_results)
        self.completed.emit()
