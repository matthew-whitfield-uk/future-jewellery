#!/usr/bin/env python3
"""Open the review viewer: a browser page that spins every model in models/.

    python tools/viewer.py              # serve on this computer, open the browser
    python tools/viewer.py --lan        # also serve to your phone on the same Wi-Fi
    python tools/viewer.py --manifest   # only write viewer/models.json (for a static host)

Standard library only. The page lists every .glb under models/ and reads the
weight file next to each one. The list is rebuilt every time the page loads,
so after a `git pull` a refresh is enough.
"""
from __future__ import annotations

import argparse
import json
import socket
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
MANIFEST = ROOT / "viewer" / "models.json"


def weight_file_for(glb: Path) -> Path | None:
    """<variant>.weight.json for multi-variant pieces, weight.json for single ones."""
    own = glb.with_name(f"{glb.stem}.weight.json")
    if own.is_file():
        return own
    shared = glb.with_name("weight.json")
    if shared.is_file() and len(list(glb.parent.glob("*.glb"))) == 1:
        return shared
    return None


def build_manifest(models: Path = MODELS, root: Path = ROOT) -> dict:
    groups: dict[str, list[dict]] = {}
    for glb in sorted(models.rglob("*.glb")):
        rel = glb.relative_to(models)
        # Group by the folder directly under models/; deeper folders (variants/, bar-study/)
        # stay in the variant label.
        group = rel.parts[0] if len(rel.parts) > 1 else "(loose)"
        label = "/".join(rel.parts[1:-1] + (glb.stem,)) if len(rel.parts) > 1 else glb.stem
        entry = {"name": label, "glb": "../" + glb.relative_to(root).as_posix(), "weight": None}
        wf = weight_file_for(glb)
        if wf:
            try:
                entry["weight"] = json.loads(wf.read_text(encoding="utf-8"))
                entry["weight"].pop("params", None)  # keep the manifest small
            except (OSError, ValueError) as err:
                print(f"warning: could not read {wf}: {err}", file=sys.stderr)
        groups.setdefault(group, []).append(entry)
    return {
        "pieces": [{"piece": g, "variants": v} for g, v in groups.items()],
    }


def write_manifest() -> dict:
    manifest = build_manifest()
    MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    return manifest


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] == "/viewer/models.json":
            body = json.dumps(build_manifest()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, fmt, *args):  # quiet
        pass


def lan_address() -> str | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet is sent
            return s.getsockname()[0]
    except OSError:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lan", action="store_true", help="listen on the local network so a phone can open it")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-open", action="store_true", help="do not open a browser window")
    ap.add_argument("--manifest", action="store_true", help="write viewer/models.json and exit")
    args = ap.parse_args()

    manifest = write_manifest()
    count = sum(len(p["variants"]) for p in manifest["pieces"])
    if args.manifest:
        print(f"wrote {MANIFEST.relative_to(ROOT)}: {count} models")
        return 0

    for p in manifest["pieces"]:
        head = next(iter(p["variants"]))["glb"]
        if (ROOT / head.removeprefix("../")).read_bytes()[:20].startswith(b"version https://git-lfs"):
            print("warning: the model files are Git LFS placeholders. Install git-lfs, run `git lfs install` and `git lfs pull`.",
                  file=sys.stderr)
            break

    host = "0.0.0.0" if args.lan else "127.0.0.1"
    server = ThreadingHTTPServer((host, args.port), partial(Handler, directory=str(ROOT)))
    url = f"http://localhost:{args.port}/viewer/"
    print(f"{count} models found. Viewer: {url}")
    if args.lan:
        ip = lan_address()
        if ip:
            print(f"On your phone (same Wi-Fi): http://{ip}:{args.port}/viewer/")
    print("Press Ctrl+C to stop.")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
