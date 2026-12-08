#!/usr/bin/env python3
"""Tiny local review site: plays the original clips straight from disk (no copies),
and saves the reviewer's selections and notes to review.json next to this file.

    python3 server.py [clips.json] [port]

Only the files listed in clips.json are served, and only on 127.0.0.1.
"""
import http.server, json, os, re, sys, time, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "clips.json")
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8777
# clips.json -> review.json, clips_sample.json -> review_sample.json, in the same folder
_base = os.path.basename(DATA)
SAVE = os.path.join(os.path.dirname(DATA),
                    _base.replace("clips", "review", 1) if "clips" in _base else "review_" + _base)
CHUNK = 1 << 20


def load_clips():
    with open(DATA) as f:
        return json.load(f)


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):  # keep the terminal quiet
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "index.html"), "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/clips":
            self.send_json(load_clips())
        elif path == "/api/review":
            self.send_json(json.load(open(SAVE)) if os.path.exists(SAVE) else {})
        elif m := re.fullmatch(r"/clip/([\w-]+)", path):
            clip = next((c for c in load_clips()["clips"] if c["label"] == m.group(1)), None)
            if clip and os.path.exists(clip["path"]):
                self.stream(clip["path"])
            else:
                self.send_error(404, "clip not found (is the drive plugged in?)")
        else:
            self.send_error(404)

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/review":
            return self.send_error(404)
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        data["_saved_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        tmp = SAVE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
        os.replace(tmp, SAVE)
        self.send_json({"saved": data["_saved_at"]})

    def stream(self, path):
        """Serve a video file with HTTP Range support so the player can seek."""
        size = os.path.getsize(path)
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        if rng and (m := re.match(r"bytes=(\d*)-(\d*)", rng)):
            if m.group(1):
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
            elif m.group(2):  # suffix range: last N bytes
                start = max(0, size - int(m.group(2)))
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        try:
            with open(path, "rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    buf = f.read(min(CHUNK, left))
                    if not buf:
                        break
                    self.wfile.write(buf)
                    left -= len(buf)
        except OSError:
            # The player stopped reading (seek, pause, page reload): normal. On macOS this
            # shows up as BrokenPipe, ConnectionReset or Errno 55 "No buffer space available".
            pass


if __name__ == "__main__":
    print(f"Review site: http://127.0.0.1:{PORT}  (notes saved to {SAVE})", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
