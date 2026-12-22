"""Read-only verification of a published or staged Replica v1 index."""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import original
from record_validation import read_json, parse_json_record

HEADER = ['source_id', 'target_id', 'field', 'occurrences', 'evidence']
FILES = ('objects.jsonl', 'references.tsv', 'receipt.json')
STATES = {'ok', 'partial', 'raw', 'failed', 'unknown'}


def require(ok, location, reason):
    if not ok:
        raise ValueError(f'{location}: {reason}')


def text(value):
    return isinstance(value, str) and bool(value.strip())


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            value.update(chunk)
    return value.hexdigest()


def verify_file(path, entry, at):
    require(path.is_file() and not path.is_symlink(), at, f'missing or linked file {path}')
    require(type(entry.get('size')) is int and entry['size'] == path.stat().st_size, at, 'size mismatch')
    require(entry.get('sha256') == digest(path), at, 'sha256 mismatch')


def check_object(row, entries, ids, at):
    require(isinstance(row, dict), at, 'expected object')
    key = row.get('id')
    at += f' [{key}]'
    require(text(key) and key not in ids and not re.search(r'[\t\r\n]', key), at, 'invalid or duplicate id')
    for field in ('type', 'category', 'source_file'):
        require(text(row.get(field)), at, f'missing {field}')
    require(isinstance(row.get('name'), str), at, 'name')
    number = row.get('object_id')
    kind = row.get('id_kind', 'integer')
    require(kind in ('integer', 'file', 'opaque') and text(number), at, 'object_id must be a string')
    if kind == 'integer':
        require(re.fullmatch(r'-?[0-9]+', number), at, 'object_id must be a decimal string')
    require(row.get('decode_status') in STATES, at, 'decode_status')
    require(row.get('lifecycle', 'active') in ('active', 'superseded', 'void', 'deleted'), at, 'lifecycle')
    errors = row.get('errors', [])
    require(isinstance(errors, list) and all(map(text, errors)), at, 'errors')
    outputs = row.get('outputs')
    require(isinstance(outputs, list) and (outputs or errors), at, 'outputs or failure reason required')
    for item in outputs:
        require(isinstance(item, dict) and item.get('role') in ('preview', 'fields', 'raw', 'export'),
                at, 'output role')
        require(item.get('path') in entries, at, f'unregistered output {item.get("path")}')
    ids.add(key)


def source_dir(root):
    if original.legacy(root):
        return root / 'data/extracted'
    version = original.baseline(root)
    if not version:
        raise ValueError("missing original/baseline.json")
    return root / 'original' / version / 'extracted'


def validate(project, directory):
    root = project.resolve()
    prefix = source_dir(root).relative_to(root).as_posix() + "/"
    manifest = read_json(directory / 'manifest.json')
    require(type(manifest.get('index_version')) is int and manifest['index_version'] == 1,
            'manifest.json', 'unsupported index_version')
    require(text(manifest.get('app_version')), 'manifest.json', 'app_version')
    require(isinstance(manifest.get('entries'), list), 'manifest.json', 'entries')
    entries = {}
    for i, entry in enumerate(manifest['entries']):
        name = entry.get('path')
        at = f'manifest.json entries[{i}] {name}'
        require(text(name) and name.startswith(prefix) and '\\' not in name
                and not {'', '.', '..'}.intersection(name.split('/')) and name not in entries,
                at, 'unsafe or duplicate path')
        path = root / name
        require(path.resolve() == path, at, 'symlink not allowed')
        entries[name] = entry
    require(isinstance(manifest.get('indexes'), dict) and set(manifest['indexes']) == set(FILES),
            'manifest.json', 'expected objects.jsonl, references.tsv and receipt.json')
    for name in FILES:
        path = directory / name
        require(path.is_file() and not path.is_symlink(), name, 'missing or linked index')
    ids = set()
    states = Counter()
    with (directory / FILES[0]).open(encoding='utf8') as stream:
        for n, line in enumerate(stream, 1):
            at = f'objects.jsonl:{n}'
            try:
                row = parse_json_record(line)
            except ValueError as exc:
                raise ValueError(f'{at}: {exc}') from exc
            check_object(row, entries, ids, at)
            states[row['decode_status']] += 1
    count = 0
    with (directory / FILES[1]).open(encoding='utf8', newline='') as stream:
        reader = csv.reader(stream, delimiter='\t', strict=True)
        require(next(reader, None) == HEADER, 'references.tsv:1', 'header')
        for fields in reader:
            at = f'references.tsv:{reader.line_num}'
            require(len(fields) == len(HEADER), at, 'column count')
            source, target, _, occurrences, evidence = fields
            for key in (source, target):
                require(key in ids, at, f'unknown object {key}')
            require(not occurrences or re.fullmatch('[1-9][0-9]*', occurrences), at, 'occurrences')
            require(text(evidence), at, 'evidence')
            count += 1
    receipt = read_json(directory / 'receipt.json')
    stats = dict(objects=len(ids), references=count, states=dict(states))
    require(receipt.get('app_version') == manifest['app_version'], 'receipt.json', 'app_version mismatch')
    counts = receipt.get('counts')
    require(isinstance(counts, dict) and isinstance(counts.get('states'), dict)
            and all(type(v) is int for v in (counts.get('objects'), counts.get('references'),
                                             *counts['states'].values())) and counts == stats, 'receipt.json', f'expected counts {stats}')
    for field in ('inputs', 'tools'):
        require(isinstance(receipt.get(field), dict) and receipt[field], 'receipt.json', field)
    for name, sha in receipt['inputs'].items():
        require(text(name) and text(sha) and re.fullmatch('[0-9a-f]{64}', sha), 'receipt.json', 'input fingerprint')
    for name in FILES:
        verify_file(directory / name, manifest['indexes'][name], name)
    for name, entry in entries.items():
        verify_file(root / name, entry, name)
    return dict(**stats, files=len(entries))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--index', type=Path, help='staged directory (default: active extraction directory)')
    args = parser.parse_args()
    try:
        print(json.dumps(validate(args.project, args.index or source_dir(args.project)), sort_keys=True))
    except (OSError, ValueError, TypeError, AttributeError, csv.Error, RuntimeError) as exc:
        sys.exit(f'Invalid object index: {exc}')


if __name__ == '__main__':
    main()
