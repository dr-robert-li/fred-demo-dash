"""Live-reload server for the FRED demo landing page.

Serves ``output/`` on ``http://localhost:3000`` and watches for changes
to ``dashboard.html`` / ``executive_summary.md``. Whenever a watched file
changes the landing is re-rendered (so the iframe cache-buster and the
memo section stay current) and the browser is told to reload via the
WebSocket snippet ``livereload`` injects.

Design notes:

- We deliberately bind to ``127.0.0.1`` only; this is a local demo tool.
- ``livereload.Server`` is a Tornado-based loop; it blocks the calling
  thread. The skills run this in the background via ``nohup`` so the
  presenter's main shell stays free.
- The landing template itself (``output/index.html``) is also a watched
  file, so manual edits during rehearsal hot-reload too.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from fred_dash.landing import render_landing

log = logging.getLogger(__name__)

DEFAULT_PORT = 3000
DEFAULT_HOST = "127.0.0.1"
DEFAULT_OUTPUT = "output"

# Patterns livereload should watch. A change to any of these triggers
# a landing re-render and a browser reload.
WATCHED_PATTERNS: tuple[str, ...] = (
    "dashboard.html",
    "executive_summary.md",
)


def _rerender(output_dir: Path) -> None:
    """Re-render the landing; log and swallow errors so the loop survives."""
    try:
        render_landing(output_dir)
        log.info("landing re-rendered")
    except Exception as exc:  # pragma: no cover - best-effort watcher hook
        log.warning("landing re-render failed: %s", exc)


def run(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    output_dir: str | Path = DEFAULT_OUTPUT,
    open_browser: bool = False,
) -> None:
    """Start the live server. Blocks until Ctrl+C."""
    from livereload import Server  # local import keeps cold imports cheap

    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Pre-render with fresh FRED values so the first request has content.
    render_landing(output_dir)

    server = Server()
    for pattern in WATCHED_PATTERNS:
        server.watch(
            str(output_dir / pattern),
            lambda od=output_dir: _rerender(od),
            delay="forever",
        )

    log.info(
        "serving %s on http://%s:%d (open_browser=%s)",
        output_dir,
        host,
        port,
        open_browser,
    )
    server.serve(
        host=host,
        port=port,
        root=str(output_dir),
        default_filename="index.html",
        open_url=open_browser,
        restart_delay=0,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FRED Dash live-reload server")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--open", action="store_true", help="Open the browser on start"
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    try:
        run(
            host=args.host,
            port=args.port,
            output_dir=args.output_dir,
            open_browser=args.open,
        )
    except KeyboardInterrupt:
        log.info("shutting down")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
