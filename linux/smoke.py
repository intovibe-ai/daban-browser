#!/usr/bin/env python3
"""Run under dbus-run-session and Xvfb on a clean Linux test machine."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread

loaded = Event()
restored = Event()


class Probe(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/first":
            loaded.set()
        elif self.path == "/again":
            restored.set()
        if self.path != "/":
            self.send_response(204)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b"""<!doctype html><title>Linux browser smoke test</title>
          <p>Daban Browser on Ubuntu</p>
          <script>
          const prior = localStorage.getItem('probe');
          localStorage.setItem('probe', 'ok');
          // Onboarding can cover the new tab and suspend animation frames.
          if (document.querySelector('p').textContent === 'Daban Browser on Ubuntu')
              fetch(prior === 'ok' ? '/again' : '/first');
          </script>""")


def launch(home, url, goal):
    environment = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"),
                       XDG_CACHE_HOME=str(home / ".cache"), XDG_DATA_HOME=str(home / ".local/share"))
    environment.pop("DABAN_USER_DATA", None)
    process = subprocess.Popen(["daban-browser", url], env=environment)
    try:
        for _ in range(90):
            if process.poll() is not None:
                raise RuntimeError(f"Browser exited early: {process.returncode}")
            if goal.wait(0.5):
                break
        else:
            raise TimeoutError("No JavaScript confirmation from the page")
        if not (home / ".config/daban-browser").is_dir():
            raise RuntimeError("Unexpected browser profile location")
        subprocess.run(["xdotool", "search", "--sync", "--onlyvisible", "--pid",
                        str(process.pid)], check=True, timeout=20)
    except Exception:
        for log in home.glob(".config/daban-browser/logs/main.log"):
            print(log.read_text(errors="replace")[-2400:])
        raise
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=20)


if __name__ == "__main__":
    with TemporaryDirectory() as temp, ThreadingHTTPServer(("127.0.0.1", 0), Probe) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        launch(Path(temp), url, loaded)
        restored.clear()
        launch(Path(temp), url, restored)
        print("Daban Browser rendered the page and retained localStorage across restarts.")
