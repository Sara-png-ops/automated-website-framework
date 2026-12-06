"""Serve the bundled demo site on a free local port, so tests run offline."""
from __future__ import annotations

import threading
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Iterator

from utilities.logger import get_logger

log = get_logger("demo_server")


class _Handler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        log.debug(format, *args)


@contextmanager
def serve_directory(directory: Path) -> Iterator[str]:
    """Yield the base URL of a temporary HTTP server for `directory`."""
    if not directory.is_dir():
        raise FileNotFoundError(f"Site directory not found: {directory}")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(directory)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_address[1]}"
    log.info("Serving %s at %s", directory, url)
    try:
        yield url
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
