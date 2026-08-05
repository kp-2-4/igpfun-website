#!/usr/bin/env python3
"""Local preview server for website/.

    python3 tools/serve.py [port]      # default 8000, then open http://localhost:8000/

Why this exists rather than `python3 -m http.server --directory website`:
that module evaluates os.getcwd() while parsing its arguments, which fails
outright if the process is started from a directory it cannot read. This script
resolves the site directory from __file__ and chdirs before anything else.

The site MUST be viewed over http, not by opening files directly. Browsers block
fetch() on file:// URLs, so the race briefing page cannot load its config there.
"""

import os
import sys
import http.server
import socketserver

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "website")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SITE, **kwargs)

    def end_headers(self):
        # Never let a stale briefing config linger during local testing.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    os.chdir(SITE)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        print("serving %s at http://localhost:%d/" % (SITE, port), flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
