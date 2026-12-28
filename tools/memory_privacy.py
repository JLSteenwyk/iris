"""Block a local Iris profile or private gallery review from a public tree or kit."""

import io
import json
import zipfile
from pathlib import PurePosixPath


def check_file(name, read):
    """Inspect Iris's own storage formats, never extract or execute a member."""
    path = PurePosixPath(name)
    if "/.iris/memory/" in "/" + str(path) or path.match(".iris-memory-*.tmp"):
        raise ValueError(f"Private memory directory or unfinished write in {name}.")
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(io.BytesIO(read())) as book:
            check_archive(book)
    elif path.suffix.lower() in (".html", ".htm"):
        if b'data-iris-private="reference-review"' in read():
            raise ValueError(f"Private reference gallery in {name}.")
    elif path.suffix.lower() == ".json":
        try:
            obj = json.loads(read())
        except (ValueError, UnicodeError):
            if path.name in ("profile.json", "recovery.json"):
                raise ValueError(f"Unreadable possible memory profile in {name}.") from None
            return
        if isinstance(obj, dict) and {"enabled", "revision", "version", "rules"} <= obj.keys():
            raise ValueError(f"Private memory profile in {name}. Export selected rules instead.")


def check_archive(book):
    for info in book.infolist():
        if not info.is_dir():
            check_file(info.filename, lambda entry=info: book.read(entry))


def check_public_tree(root):
    for path in root.rglob("*"):
        if path.is_file():
            check_file(path.relative_to(root).as_posix(), path.read_bytes)
