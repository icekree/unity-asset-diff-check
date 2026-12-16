"""Compare ZIP members or Unity object payloads against an exact change list."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def fingerprint(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.hexdigest()


def zip_index(path):
    result = {}
    with zipfile.ZipFile(path) as archive:
        for item in archive.infolist():
            if item.filename in result:
                raise ValueError(f"Duplicate member: {item.filename}")
            with archive.open(item) as stream:
                result[item.filename] = fingerprint(stream)
    return result


def object_index(objects):
    result = {}
    for obj in objects:
        key = f"{obj.assets_file.name}:{obj.path_id}:{obj.type.name}"
        if key in result:
            raise ValueError(f"Ambiguous object: {key}")
        result[key] = hashlib.sha256(obj.get_raw_data()).hexdigest()
    if not result:
        raise ValueError("No readable Unity objects")
    return result


def index(path, mode):
    if mode == "zip":
        return zip_index(path)
    import UnityPy

    return object_index(UnityPy.load(path.read_bytes()).objects)


def compare(before, after):
    return {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "modified": sorted(
            k for k in before.keys() & after.keys() if before[k] != after[k]
        ),
    }


def matches(changes, expected):
    if not isinstance(expected, dict) or set(expected) - set(changes):
        raise ValueError("Expected an object with added, removed or modified arrays")
    normalized = {}
    for k in changes:
        values = expected.get(k, [])
        if (
            not isinstance(values, list)
            or not all(isinstance(v, str) for v in values)
            or len(set(values)) != len(values)
        ):
            raise ValueError("Each change list needs unique strings")
        normalized[k] = sorted(values)
    return normalized == changes


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("--mode", choices=["zip", "unity"], default="zip")
    cli.add_argument(
        "--expect", type=Path, help="exact JSON change list (default: no changes)"
    )
    args = cli.parse_args()
    try:
        expected = json.loads(args.expect.read_bytes()) if args.expect else {}
        changes = compare(index(args.before, args.mode), index(args.after, args.mode))
        ok = matches(changes, expected)
    except Exception as exc:
        cli.error(str(exc))
    print(json.dumps({"mode": args.mode, "matches": ok, "changes": changes}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
