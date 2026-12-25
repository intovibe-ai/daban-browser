#!/usr/bin/env python3
"""Exercise the installed BrowserMCP bridge and real GTK dialogs in a private Xvfb."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from queue import Queue
import signal
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread
import time


ready = Event()
answers = Queue()


class Probe(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"""<!doctype html><title>Dialog test</title>
                <button id="confirm">Confirm</button>
                <button id="pair">Two consecutive dialogs</button>
                <button id="alert">Alert</button>
                <script>
                document.querySelector('#confirm').onclick = () => setTimeout(() => {
                    fetch('/answer/' + confirm('Daban dialog test'));
                }, 150);
                document.querySelector('#pair').onclick = () => setTimeout(() => {
                    const first = confirm('First');
                    const second = confirm('Second');
                    fetch('/answer/' + first + '-' + second);
                }, 150);
                document.querySelector('#alert').onclick = () => setTimeout(() => {
                    alert('Notice');
                    fetch('/answer/ack');
                }, 150);
                fetch('/ready');
                </script>""")
            return
        if self.path == "/ready":
            ready.set()
        if self.path.startswith("/answer/"):
            answers.put(self.path.removeprefix("/answer/"))
        self.send_response(204)
        self.end_headers()


class Bridge:
    def __init__(self, process):
        self.process = process
        self.seq = 0
        self.rpc("initialize", protocolVersion="2025-06-18", capabilities={},
                 clientInfo={"name": "dialog-smoke", "version": "1"})
        self.rpc("notifications/initialized")

    def rpc(self, method, **params):
        request = dict(jsonrpc="2.0", method=method, params=params)
        if not method.startswith("notifications/"):
            self.seq += 1
            request["id"] = self.seq
        print(json.dumps(request), file=self.process.stdin, flush=True)
        if "id" not in request:
            return
        for line in self.process.stdout:
            response = json.loads(line)
            if response.get("id") == self.seq:
                if "error" in response:
                    raise RuntimeError(response["error"])
                return response["result"]
        raise RuntimeError("Daban MCP bridge closed unexpectedly")

    def call(self, name, **arguments):
        result = self.rpc("tools/call", name=name, arguments=arguments)
        text = result["content"][0]["text"]
        if result.get("isError"):
            raise RuntimeError(text)
        data = json.loads(text)
        if not data["ok"]:
            raise RuntimeError(data)
        return data

    def js(self, code):
        return self.call("js", code=code).get("value")


def dialogs(pid):
    windows = subprocess.check_output(
        ["xdotool", "search", "--onlyvisible", "--pid", str(pid)], text=True)
    visible = set()
    for wid in windows.split():
        # A closing GTK window can vanish between search and xprop.
        prop = subprocess.run(["xprop", "-id", wid, "_NET_WM_WINDOW_TYPE"],
                              capture_output=True, text=True)
        if prop.returncode and "BadWindow" not in prop.stderr:
            raise RuntimeError(prop.stderr)
        if "_NET_WM_WINDOW_TYPE_DIALOG" in prop.stdout:
            visible.add(wid)
    return visible


def wait_for(check, message):
    for _ in range(60):
        if value := check():
            return value
        time.sleep(0.05)
    raise TimeoutError(message)


def exercise(mcp, url, pid):
    tab = mcp.call("claim_tab", url=url)["tabId"]
    mcp.js(f"let t=await browser.tabs.get({json.dumps(tab)}); await t.dialog.get()")

    def click(selector):
        mcp.call("tab_act", tabId=tab, action=dict(action="click", settleMs=0,
                                                  target={"selector": selector}))

    def expect_dialog(message):
        pending = wait_for(lambda: mcp.js("await browser.pending.list()"), "Missing MCP dialog")
        if (len(pending) != 1 or pending[0]["kind"] != "js_dialog"
                or pending[0]["detail"]["message"] != message):
            raise AssertionError(pending)
        opened = wait_for(lambda: dialogs(pid), "Native dialog never appeared")
        if len(opened) != 1:
            raise AssertionError(f"Overlapping native dialogs: {opened}")
        return pending[0]["id"], opened.pop()

    def verify(expected):
        answer = answers.get(timeout=5)
        if answer != expected or mcp.js("await browser.pending.list()") != []:
            raise AssertionError(f"Page returned {answer}, expected {expected}, or MCP still pending")
        wait_for(lambda: not dialogs(pid), "Native dialog still visible after MCP answer")
        print(f"Page returned {answer}, no pending request or visible dialog", flush=True)

    for api, choice in [("pending", "accept"), ("dialog", "dismiss"),
                        ("dialog", "accept"), ("pending", "dismiss")]:
        click("#confirm")
        request, window = expect_dialog("Daban dialog test")
        print(f"{api}.{choice} on GTK window {window}", flush=True)
        if api == "pending":
            mcp.js(f'await browser.pending.resolve({json.dumps(request)}, {{choice: "{choice}"}})')
        else:
            mcp.js(f"await t.dialog.{choice}()")
        verify("true" if choice == "accept" else "false")

    click("#pair")
    _, first = expect_dialog("First")
    mcp.js("await t.dialog.accept()")
    _, second = expect_dialog("Second")
    if first == second:
        raise AssertionError("Previous native dialog still visible")
    mcp.js("await t.dialog.dismiss()")
    verify("true-false")

    click("#alert")
    expect_dialog("Notice")
    mcp.js("await t.dialog.accept()")
    verify("ack")

    # A human can still dismiss the native box while MCP is attached.
    click("#confirm")
    _, window = expect_dialog("Daban dialog test")
    subprocess.run(["xdotool", "windowfocus", "--sync", window, "key", "Escape"],
                   check=True, timeout=5)
    verify("false")
    mcp.call("release_tab", tabId=tab)
    print("Daban Browser passed MCP, consecutive dialog, alert and keyboard checks.")


def run(home, url):
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"),
               XDG_CACHE_HOME=str(home / ".cache"), XDG_DATA_HOME=str(home / ".local/share"))
    env.pop("DABAN_USER_DATA", None)
    launcher = home / ".config/daban-browser/bin/daban-mcp"
    with subprocess.Popen(["daban-browser", url], env=env) as browser:
        try:
            if not ready.wait(30):
                raise TimeoutError("Page did not load")
            wait_for(launcher.is_file, "Missing daban-mcp launcher")
            with subprocess.Popen([launcher], env=env, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True) as bridge:
                try:
                    mcp = Bridge(bridge)
                    exercise(mcp, url, browser.pid)
                    # Verify long-lived MCP stdio bridge survives browser exit and reconnects / relaunches on demand.
                    ready.clear()
                    browser.terminate()
                    browser.wait(timeout=20)
                    time.sleep(0.4)
                    if bridge.poll() is not None:
                        raise AssertionError(f"daban-mcp exited ({bridge.returncode}) when browser closed")
                    if mcp.rpc("ping") != {}:
                        raise AssertionError("daban-mcp failed offline ping after browser closed")
                    reopened = mcp.call("open_tab", url=url)
                    if not ready.wait(30):
                        raise TimeoutError("Page did not reload in auto-relaunched Daban Browser")
                    mcp.call("close_tab", tabId=reopened["tabId"])
                    print("Daban MCP bridge survived browser exit and auto-relaunched on open_tab.")
                finally:
                    bridge.stdin.close()
                    subprocess.run(["pkill", "-TERM", "-f", "^/opt/daban-browser/daban-browser"],
                                   check=False)
                    for _ in range(80):
                        if subprocess.run(["pgrep", "-f", "^/opt/daban-browser/daban-browser"],
                                          stdout=subprocess.DEVNULL).returncode != 0:
                            break
                        time.sleep(0.1)
        finally:
            if browser.poll() is None:
                browser.terminate()


if __name__ == "__main__":
    signal.alarm(90)
    with TemporaryDirectory() as temp, ThreadingHTTPServer(("127.0.0.1", 0), Probe) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        run(Path(temp), f"http://127.0.0.1:{server.server_port}/")
