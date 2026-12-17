"""Run against disposable workspaces. No writes to a real game project."""

import json, subprocess, sys, tempfile, time, sqlite3
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread

tool = Path(__file__).resolve().parents[1]


def cli(app, cmd, ok=True):
    r = subprocess.run(
        [
            tool.parent / "gktlab-art-studio",
            *(["--gallery"] if app == "gallery" else []),
            cmd,
            "--project",
            root,
            "--no-open",
        ],
        capture_output=True,
        text=True,
    )
    assert (r.returncode == 0) == ok, r.stdout + r.stderr
    return r.stdout


def api(route, port=43763, body=None, code=200):
    origin = "http://127.0.0.1:" + str(port)
    try:
        with urlopen(
            Request(
                origin + "/api/gallery/" + route,
                json.dumps(body).encode() if body else None,
                headers={"Content-Type": "application/json", "Origin": origin},
            )
        ) as r:
            assert r.status == code
            return r.read() if route.startswith("media") else json.load(r)
    except HTTPError as e:
        assert e.code == code, e


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    subprocess.run(
        [sys.executable, tool / "tests/gallery-fixture.py", root, "3000", "43763"],
        check=True,
    )
    (root / "assets").mkdir()
    subprocess.run(
        [
            "node",
            tool / "studio.mjs",
            "init",
            "--project",
            root,
            "--adapter",
            "cocos",
        ],
        check=True,
    )
    index = root / ".studio/cache/index.db"
    try:
        with ThreadPoolExecutor(2) as pool:
            results = list(
                pool.map(lambda a: cli(a, "open"), ["gallery", "art-studio"])
            )
        assert sum(x.count("rebuilt") for x in results) == 1, results
        assert len(api("detail?id=asset:0")["item"]["outputs"]) == 2
        assert api("detail?id=asset:1")["item"]["decode_status"] == "unknown"
        assert api("detail?id=asset:2")["item"]["object_id"] == "uuid@2"
        assert api("detail?id=asset:1")["incoming"][0]["id"] == "asset:0"
        assert api("media?path=data/extracted/a.txt") == b"Cocos subasset"
        api("media?path=ports.json", code=404)
        payload = {"asset:1": {"note": "legacy", "star": True}}
        assert api("import", body=payload)["added"] == 1
        assert api("detail?id=asset:1", 43763)["annotation"]["note"] == "legacy"
        api(
            "save",
            43763,
            {"asset:1": {"star": True, "note": "shared", "tags": "testtag"}},
        )
        assert api("import", body=payload)["skipped"] == 1
        assert api("list?tab=saved&q=testtag")["total"] == 1
        print("v1, single writer, annotations, import OK")
        assert "running" in cli("art-studio", "status")
        assert urlopen("http://127.0.0.1:43763/gallery").status == 200
        cli("gallery", "stop")
        assert "stopped" in cli("art-studio", "status")
        (root / ".studio/project.json").unlink()
        cli("gallery", "open")
        assert api("list?tab=all")["total"] == 3000
        print("shared shutdown and gallery without configuration OK")
        cli("art-studio", "stop")
        with HTTPServer(("127.0.0.1", 43763), BaseHTTPRequestHandler) as other:
            Thread(target=other.serve_forever, daemon=True).start()
            for cmd in ["open", "stop"]:
                cli("gallery", cmd, False)
            other.shutdown()
        digest = index.stat().st_ino
        proc = subprocess.Popen(
            [sys.executable, tool / "src/gallery/index.py", root, "rebuild"]
        )
        for _ in range(5000):
            if any(index.parent.glob("stage-*")):
                break
            time.sleep(0.001)
        proc.kill()
        proc.wait()
        assert proc.returncode < 0 and index.stat().st_ino == digest
        assert sqlite3.connect(index).execute("pragma integrity_check").fetchone() == (
            "ok",
        )
        index.write_bytes(b"broken")
        assert "rebuilt" in cli("gallery", "open")
        assert api("detail?id=asset:1")["annotation"]["note"] == "shared"
        (root / "data/extracted/a.txt").unlink()
        api("media?path=data/extracted/a.txt", code=404)
        cli("gallery", "check", False)
        print("port conflict, interrupted rebuild, cache recovery, missing media OK")
    finally:
        for app in ["gallery", "art-studio"]:
            cli(app, "stop")
