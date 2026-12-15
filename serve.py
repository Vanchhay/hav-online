
#!/usr/bin/env python3
"""Threaded static server for local mobile preview."""

import os
import functools
import http.server
import socket


ROOT = "/Users/vanchhaypav/Documents/hav-online"
os.chdir(ROOT)


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            # Client disconnected while downloading.
            pass


Handler = functools.partial(
    NoCacheHandler,
    directory=ROOT
)

PORT = int(os.environ.get("PORT", "8781"))
HOST = os.environ.get("HOST", "0.0.0.0")


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 1))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


with Server((HOST, PORT), Handler) as httpd:

    print(f"serving {ROOT}", flush=True)
    print(f"  this mac : http://127.0.0.1:{PORT}", flush=True)

    ip = lan_ip()

    if HOST == "0.0.0.0" and ip:
        print(f"  phone    : http://{ip}:{PORT}", flush=True)

    httpd.serve_forever()
