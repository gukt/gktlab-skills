import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'skills/replica/scripts'))
from check_object_index import digest, source_dir, validate


class ObjectIndex(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.stage = self.root / 'stage'
        self.stage.mkdir()
        self.name = 'data/extracted/assets/sample.bin'
        self.file = self.root / self.name
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(b'abc')
        self.rows = [
            dict(id='A', name='sprite', source_file='source', object_id='9223372036854775807',
                 type='Sprite', category='images', decode_status='partial',
                 outputs=[dict(role=k, path=self.name) for k in ('raw', 'export')]),
            dict(id='B', name='icon', source_file='icon.png', object_id='icon.png', id_kind='file',
                 type='PNG', category='native', decode_status='failed', outputs=[], errors=['missing'])]
        self.tsv = 'source_id\ttarget_id\tfield\toccurrences\tevidence\nA\tB\t"tab\there"\t1\tstatic\n'
        self.receipt = dict(app_version='1', inputs={'input': digest(self.file)}, tools={'test': '1'},
                            counts=dict(objects=2, references=1, states=dict(partial=1, failed=1)))
        self.entry = dict(path=self.name, size=3, sha256=digest(self.file))

    def test_version_selects_extracted_directory(self):
        base = self.root / 'original'
        base.mkdir()
        (base / 'baseline.json').write_text('{"version":"1.2"}')
        self.assertEqual(source_dir(self.root), base / '1.2' / 'extracted')

    def write(self):
        files = {'receipt.json': json.dumps(self.receipt), 'references.tsv': self.tsv,
                 'objects.jsonl': ''.join(json.dumps(r) + '\n' for r in self.rows)}
        indexes = {}
        for name, content in files.items():
            path = self.stage / name
            path.write_text(content)
            indexes[name] = dict(size=path.stat().st_size, sha256=digest(path))
        manifest = dict(index_version=1, app_version='1', entries=[self.entry], indexes=indexes)
        (self.stage / 'manifest.json').write_text(json.dumps(manifest))

    def reject(self, reason):
        self.write()
        with self.assertRaisesRegex(ValueError, reason):
            validate(self.root, self.stage)

    def test_large_id_file_id_and_multiple_outputs(self):
        self.write()
        self.assertEqual(validate(self.root, self.stage)['objects'], 2)

    def test_duplicate(self):
        self.rows.append(self.rows[0])
        self.reject('objects.jsonl:3.*duplicate')

    def test_integer_precision(self):
        self.rows[0]['object_id'] = 9223372036854775807
        self.reject('objects.jsonl:1.*object_id')

    def test_no_reason(self):
        self.rows[1]['errors'] = []
        self.reject('failure reason')

    def test_path(self):
        self.entry['path'] = 'data/extracted/../secret'
        self.reject('unsafe')

    def test_link(self):
        self.file.unlink()
        self.file.symlink_to(self.stage / 'objects.jsonl')
        self.reject('symlink')

    def test_missing_registration(self):
        self.rows[0]['outputs'][0]['path'] = 'data/extracted/missing'
        self.reject('unregistered')

    def test_dangling(self):
        self.tsv = self.tsv.replace('A\tB', 'A\tX')
        self.reject('references.tsv:2.*X')

    def test_build(self):
        self.receipt['app_version'] = '2'
        self.reject('app_version mismatch')

    def test_counts(self):
        self.receipt['counts']['references'] = 2
        self.reject('expected counts')

    def test_file_hash(self):
        self.file.write_bytes(b'xyz')
        self.reject('sha256 mismatch')

    def test_interrupted_publish(self):
        self.write()
        (self.stage / 'objects.jsonl').write_text('{"id":')
        with self.assertRaisesRegex(ValueError, 'objects.jsonl:1'):
            validate(self.root, self.stage)

    def test_non_json_constant(self):
        self.rows[0]['extension'] = float('nan')
        self.reject('objects.jsonl:1.*NaN')

    def test_index_digest_after_valid_edit(self):
        self.write()
        path = self.stage / 'objects.jsonl'
        path.write_text(path.read_text().replace('sprite', 'Sprite'))
        with self.assertRaisesRegex(ValueError, 'objects.jsonl.*sha256'):
            validate(self.root, self.stage)

    def test_documented_examples(self):
        spec = Path(__file__).resolve().parents[2] / 'skills/replica/extract/references/object-index.md'
        raw = spec.read_text()
        self.rows = [json.loads(line) for line in raw.split('```jsonl\n')[1].split('```')[0].splitlines()]
        self.tsv = raw.split('```tsv\n')[1].split('```')[0]
        self.receipt['counts']['states'] = dict(ok=1, failed=1)
        self.entry['path'] = self.rows[0]['outputs'][0]['path']
        path = self.root / self.entry['path']
        path.parent.mkdir(parents=True)
        self.file.rename(path)
        (self.root / "original/baseline.json").write_text('{"version":"1"}')
        self.write()
        self.assertEqual(validate(self.root, self.stage)['references'], 1)
