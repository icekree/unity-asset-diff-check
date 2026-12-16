import json
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace as NS
from zipfile import ZipFile

import asset_diff as d


class Diff(unittest.TestCase):
    def test_changes(self):
        delta = d.compare({"a": 1, "b": 2, "c": 3}, {"b": 4, "c": 3, "d": 1})
        self.assertEqual(delta, {"added": ["d"], "removed": ["a"], "modified": ["b"]})
        self.assertFalse(d.matches(delta, {"modified": ["b"]}))
        self.assertFalse(d.matches(d.compare({}, {}), {"removed": ["missing"]}))
        for v in [None, {"moved": []}, {"added": "bad"}, {"added": ["x", "x"]}]:
            with self.assertRaises(ValueError):
                d.matches(delta, v)

    def test_objects(self):
        obj = NS(
            assets_file=NS(name="scene"),
            path_id=-2,
            type=NS(name="Tree"),
            get_raw_data=lambda: b"data",
        )
        self.assertEqual(list(d.object_index([obj])), ["scene:-2:Tree"])
        with self.assertRaises(ValueError):
            d.object_index([obj, obj])
        with self.assertRaises(ValueError):
            d.object_index([])

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            p = Path(tmp) / "test.zip"
            with ZipFile(p, "w") as z:
                for x in range(2):
                    z.writestr("same", "hi")
            with self.assertRaises(ValueError):
                d.zip_index(p)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, Path("example.py").resolve()], cwd=tmp, check=True
            )
            paths = [Path(tmp) / "builds" / (n + ".zip") for n in ("before", "after")]
            original = [p.read_bytes() for p in paths]
            for flags, status in [
                ([], 1),
                (["--expect", "expected.json"], 0),
                (["--expect", paths[0]], 2),
            ]:
                result = subprocess.run(
                    [sys.executable, "asset_diff.py", *paths, *flags],
                    capture_output=True,
                )
                self.assertEqual(result.returncode, status, result.stderr)
                if status != 2:
                    self.assertEqual(json.loads(result.stdout)["matches"], status == 0)
            self.assertEqual(original, [p.read_bytes() for p in paths])
