"""Serve only the public RKU ONE homepage; never expose repository files."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from urllib.parse import urlsplit


class PublicOnlyHandler(SimpleHTTPRequestHandler):
    """Allow the single self-contained homepage and deny every other path."""

    def _serve_homepage(self):
        path = urlsplit(self.path).path
        if path not in ("/", "/index.html"):
            self.send_error(404, "Not found")
            return
        self.path = "/index.html"
        super().do_GET()

    def do_GET(self):
        self._serve_homepage()

    def do_HEAD(self):
        path = urlsplit(self.path).path
        if path not in ("/", "/index.html"):
            self.send_error(404, "Not found")
            return
        self.path = "/index.html"
        super().do_HEAD()

    def list_directory(self, path):
        self.send_error(404, "Directory listing disabled")
        return None


def main():
    root = Path(__file__).resolve().parent
    handler = partial(PublicOnlyHandler, directory=str(root))
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
