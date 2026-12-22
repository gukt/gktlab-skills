#!/usr/bin/env python3
"""Index captured media without claiming that metadata verifies visual content."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.apng', '.mov', '.mp4', '.m4v', '.webm', '.mkv', '.wav', '.mp3', '.m4a', '.ogg'}

def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(block)
    return sha.hexdigest()

def index_file(path: Path, root: Path, ffprobe: str | None) -> dict:
    entry = {'file': path.relative_to(root).as_posix(), 'bytes': path.stat().st_size,
             'sha256': digest(path), 'visual_review_required': True}
    if entry['bytes'] == 0:
        return {**entry, 'metadata_status': 'error', 'error': 'Empty file'}
    if not ffprobe:
        return {**entry, 'metadata_status': 'unavailable', 'error': 'ffprobe not found; metadata not verified'}
    try:
        result = subprocess.run([ffprobe, '-v', 'error', '-show_entries',
            'format=format_name,duration:stream=index,codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,duration,sample_rate,channels',
            '-of', 'json', str(path)], capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {**entry, 'metadata_status': 'error', 'error': str(error)}
    if result.returncode:
        return {**entry, 'metadata_status': 'error', 'error': result.stderr.strip()[:2000]}
    try:
        metadata = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        return {**entry, 'metadata_status': 'error', 'error': str(error)}
    if not isinstance(metadata, dict) or not isinstance(metadata.get('streams'), list) or not metadata['streams']:
        return {**entry, 'metadata_status': 'error', 'error': 'No media streams reported'}
    return {**entry, 'metadata_status': 'ok', 'probe': metadata}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.expanduser().resolve().name.casefold() == "manifest.json":
        parser.error("Use receipts/level-victory-probe.json for probe output. manifest.json is reserved for capture records.")
    root = args.directory.expanduser().resolve()
    if not root.is_dir():
        parser.error('directory must be an existing media directory')
    ffprobe = shutil.which('ffprobe')
    entries, skipped = [], []
    for path in sorted(root.rglob('*')):
        if path.suffix.lower() not in EXTENSIONS:
            continue
        if path.is_symlink() and not path.exists():
            skipped.append({"file":path.relative_to(root).as_posix(),"reason":"Broken symlink"})
            continue
        if not path.is_file():
            continue
        if not path.resolve().is_relative_to(root):
            skipped.append({'file': path.relative_to(root).as_posix(), 'reason': 'Symlink target outside selected directory'})
            continue
        try:
            entries.append(index_file(path, root, ffprobe))
        except OSError as error:
            entries.append({'file': path.relative_to(root).as_posix(), 'metadata_status': 'error', 'error': str(error), 'visual_review_required': True})
    result = {'schema_version': 1, 'created_at': datetime.now(timezone.utc).isoformat(),
              'root': str(root), 'ffprobe_available': bool(ffprobe),
              'verification_scope': 'File hashes and container metadata only; watch actual content and verify source/state separately.',
              'media': entries, 'skipped': skipped}
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + '.' + str(os.getpid()) + '.tmp')
    temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(output)
    errors = sum(entry['metadata_status'] == 'error' for entry in entries)
    print(json.dumps({'output': str(output), 'files': len(entries), 'errors': errors,
                      'metadata_unavailable': sum(entry['metadata_status'] == 'unavailable' for entry in entries),
                      'skipped': len(skipped), 'visual_content_verified': False}, ensure_ascii=False))
    return 1 if errors else 0

if __name__ == '__main__':
    raise SystemExit(main())
