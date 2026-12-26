"""Restore the exact Windows CPU runtime used in 5.1. No model is downloaded."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "src" / "engine"
MANIFEST = json.loads(Path(__file__).with_name("runtime.json").read_text("utf8"))
URL = ("https://github.com/sezejmatthias-afk/puppy-assistant/releases/download/"
       "v5.1-r1/Puppy-Assistant-5.1-CPU-Runtime.zip")


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def valid(path, digest):
    return path.is_file() and not path.is_symlink() and sha256(path) == digest


def check():
    return all(valid(ENGINE / name, digest) for name, digest in MANIFEST["files"].items())


def restore(archive):
    if ENGINE.is_symlink() or ENGINE.resolve() != ROOT / "src" / "engine":
        raise SystemExit("Expected a regular src/engine directory.")
    ENGINE.mkdir(exist_ok=True)
    if check():
        print("CPU runtime OK")
        return
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        stage = Path(temp)
        if archive is None:
            archive = stage / "runtime.zip"
            with urlopen(URL, timeout=90) as response, archive.open("wb") as out:
                if not response.geturl().startswith("https://"):
                    raise SystemExit("Expected HTTPS.")
                shutil.copyfileobj(response, out)
        if sha256(archive) != MANIFEST["archive"]:
            raise SystemExit("Runtime archive SHA-256 mismatch.")
        expected = MANIFEST["files"]
        with ZipFile(archive) as z:
            if sorted(z.namelist()) != sorted("engine/" + n for n in expected):
                raise SystemExit("Unexpected archive layout.")
            for name, digest in expected.items():
                if Path(name).name != name or name in ("", ".", ".."):
                    raise SystemExit("Invalid file name.")
                path = stage / name
                with z.open("engine/" + name) as source, path.open("xb") as out:
                    shutil.copyfileobj(source, out)
                if not valid(path, digest):
                    raise SystemExit(f"SHA-256 mismatch for {name}.")
                target = ENGINE / name
                if target.is_symlink() or (target.exists() and not valid(target, digest)):
                    raise SystemExit(f"Move your modified {name} out of src/engine before retrying.")
        for name in expected:
            if not (ENGINE / name).exists():
                os.replace(stage / name, ENGINE / name)
    if not check():
        raise SystemExit("Incomplete runtime.")
    print("CPU runtime OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, help="Use a local release ZIP instead of downloading.")
    restore(parser.parse_args().archive)
