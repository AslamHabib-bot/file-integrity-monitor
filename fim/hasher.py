import hashlib
import os
from fnmatch import fnmatch
from pathlib import Path


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def scan(root, ignore=(), skip=()):
    """Return ({relative_path: hash}, [unreadable paths]). Symlinks are skipped."""
    root = Path(root).resolve()
    skip = {Path(p).resolve() for p in skip}
    files, errors = {}, []

    def rel(p):
        return Path(p).relative_to(root).as_posix()

    def ignored(name):
        return any(fnmatch(name, x) or fnmatch(Path(name).name, x) for x in ignore)

    def on_error(e):
        errors.append(rel(e.filename))

    for folder, dirs, names in os.walk(root, onerror=on_error):
        dirs[:] = [d for d in dirs if not ignored(rel(Path(folder, d)))]
        for n in names:
            path = Path(folder, n)
            name = rel(path)
            if path.is_symlink() or path in skip or ignored(name):
                continue
            try:
                if path.is_file():
                    files[name] = hash_file(path)
            except FileNotFoundError:
                pass  # vanished during the scan
            except OSError:
                errors.append(name)
    return files, errors
