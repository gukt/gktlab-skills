import hashlib, json, sys
from pathlib import Path

root = Path(sys.argv[1])
n = int(sys.argv[2])
ext = root / "data/extracted"
ext.mkdir(parents=True, exist_ok=True)


def fingerprint(p):
    return dict(
        size=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()
    )


(root / "ports.json").write_text(
    json.dumps(dict(studio=int(sys.argv[3])))
)
(ext / "a.txt").write_text("Cocos subasset")
(ext / "part.xyz").write_text("unknown")
files = ["data/extracted/" + p for p in ["a.txt", "part.xyz"]]
with (ext / "objects.jsonl").open("w") as f:
    for i in range(n):
        row = dict(
            id=f"asset:{i}",
            object_id=f"uuid@{i}",
            id_kind="opaque",
            name=f"Subasset {i}",
            category="sprites",
            type="SpriteFrame",
            source_file="sheet.plist",
            decode_status="ok",
            outputs=[dict(role="preview", path=files[0])],
        )
        if i == 0:
            row.update(
                type="AnimationKit",
                outputs=[
                    dict(role="preview", path=files[0]),
                    dict(role="raw", path=files[1]),
                ],
            )
        if i == 1:
            row.update(
                type="Mystery",
                decode_status="unknown",
                outputs=[dict(role="raw", path=files[1])],
            )
        f.write(json.dumps(row) + "\n")
(ext / "references.tsv").write_text(
    "source_id\ttarget_id\tfield\toccurrences\tevidence\nasset:0\tasset:1\tframes\t2\tstatic\n"
)
(ext / "receipt.json").write_text(
    json.dumps(
        dict(
            inputs={"sample": "a" * 64},
            tools={"fixture": "1"},
            app_version="1",
            counts=dict(objects=n, references=1, states=dict(ok=n - 1, unknown=1)),
        )
    )
)
(ext / "manifest.json").write_text(
    json.dumps(
        dict(
            index_version=1,
            app_version="1",
            entries=[dict(path=p, **fingerprint(root / p)) for p in files],
            indexes={
                p: fingerprint(ext / p)
                for p in ["objects.jsonl", "references.tsv", "receipt.json"]
            },
        )
    )
)
