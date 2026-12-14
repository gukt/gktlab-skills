"""Find inbound text references. Report locations only, never file contents."""

import os
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote


class References:
    def __init__(self, root, targets, limit):
        self.limit = limit
        self.targets = {}
        self.summary = {}
        for raw in targets:
            path = Path(os.path.abspath(root / raw))
            if not raw or path == root or not path.is_relative_to(root):
                raise SystemExit("--refs expects a path inside the scanned root")
            key = path.relative_to(root).as_posix()
            # Keep lexical paths, never resolve or traverse symlink targets.
            strong = re.compile(r"(?<![\w.-])" + re.escape(key) + r"(?![\w.-])")
            weak = re.compile(r"(?<![\w.-])" + re.escape(path.name) + r"(?![\w.-])")
            self.targets[key] = (strong, weak)
            self.summary[key] = {
                "lines": Counter(),
                "samples": {"path": [], "name": []},
            }

    def inspect(self, key, text, links):
        for target, (strong, weak) in self.targets.items():
            if key == target or key.startswith(target + "/"):
                continue
            report = self.summary[target]
            for n, line in enumerate(text.splitlines(), 1):
                resolved = links.get(n, ())
                if any(p == target or p.startswith(target + "/") for p in resolved):
                    kind = "path"
                else:
                    line = unquote(line.replace("\\", "/"))
                    if strong.search(line):
                        kind = "path"
                    elif weak.search(line):
                        kind = "name"
                    else:
                        continue
                report["lines"][kind] += 1
                if len(report["samples"][kind]) < self.limit:
                    report["samples"][kind].append([key, n])
