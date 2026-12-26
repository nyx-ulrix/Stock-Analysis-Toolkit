"""Serves the browser demo on this computer: python demo/serve.py, then open the printed address."""

import http.server
import os
import sys

DEMO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DEMO)


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        self.directory = DEMO
        found = super().translate_path(path)
        if not os.path.exists(found):
            self.directory = ROOT
            found = super().translate_path(path)
        return found

    def end_headers(self):
        # Same headers as nginx.conf: the page needs them to wait for typed answers
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"http://localhost:{port}")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
