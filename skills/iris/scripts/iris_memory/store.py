"""Private, bounded JSON with locked read/modify/write and a current-state mirror."""

import hashlib
import json
import os
import re
import sys
import tempfile
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path

from .policy import check_rule, identity, require, schema

MAX_BYTES = 4 * 1024 * 1024
TABLES = ("rules", "references", "votes")


def directory():
    path = os.environ.get("IRIS_MEMORY_DIR")
    require(
        path is None or (path and Path(path).is_absolute()), "IRIS_MEMORY_DIR must be absolute."
    )
    return Path(path) if path else Path.home() / ".iris" / "memory"


def empty():
    return {
        "version": 2,
        "revision": 0,
        "enabled": True,
        "rules": {},
        "references": {},
        "votes": {},
        "undo": [],
    }


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "Duplicate JSON field.")
        obj[key] = value
    return obj


def reject(value):
    raise ValueError("Non-finite numbers are not allowed.")


def read_json(path, limit=MAX_BYTES, *, expected=None):
    path = Path(path)
    require(not path.is_symlink() and path.is_file(), "Choose a regular, non-symlink file.")
    with path.open("rb") as src:
        data = src.read(limit + 1)
    require(len(data) <= limit, "File exceeds the allowed size.")
    if expected is not None:
        require(
            hashlib.sha256(data).hexdigest() == expected, "File does not match the proof manifest."
        )
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)
    except (RecursionError, json.JSONDecodeError, UnicodeError) as e:
        raise ValueError("Invalid JSON. The profile was not changed.") from e


def validate_tables(tables):
    for table in TABLES:
        require(isinstance(tables[table], dict), "Invalid profile table.")
    seen = set()
    for uid, row in tables["rules"].items():
        require(re.fullmatch("rule-[0-9a-f]{16}", uid), "Invalid convention ID.")
        check_rule(row)
        require(identity(row) not in seen, "Duplicate convention for this scope.")
        seen.add(identity(row))
    if tables["references"] or tables["votes"]:
        from .gallery import validate_gallery

        validate_gallery(tables)


def validate(state):
    schema(state, empty())
    require(
        type(state["version"]) is int
        and state["version"] == 2
        and type(state["revision"]) is int
        and state["revision"] >= 0
        and type(state["enabled"]) is bool,
        "Unrecognized profile version or status.",
    )
    validate_tables(state)
    history = state["undo"]
    require(isinstance(history, list) and len(history) <= 8, "Invalid undo history.")
    for item in history:
        schema(item, TABLES)
        validate_tables(item)
    return state


def load(path):
    data = read_json(path)
    if isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 1:
        schema(data, ("version", "rules", "revision", "enabled"))
        data = {**empty(), **data, "version": 2}
    return validate(data)


@contextmanager
def locked(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not root.is_symlink() and root.is_dir(), "Choose a private profile directory.")
    lock = root / ".lock"
    require(not lock.is_symlink(), "Profile lock must not be a link.")
    with lock.open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream, fcntl.LOCK_EX)
        # The descriptor releases the lock on close, including an interrupted command.
        yield


@contextmanager
def staged(root, payload):
    """Finish and flush the bytes before touching either visible copy."""
    fd, tmp = tempfile.mkstemp(dir=root, prefix=".iris-memory-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        yield tmp
    finally:
        Path(tmp).unlink(missing_ok=True)


def write(root, state, *, destructive=False):
    validate(state)
    payload = (json.dumps(state, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    require(len(payload) <= MAX_BYTES, "Profile full. Remove unused references.")
    mirror = root / "recovery.json"
    require(
        not mirror.is_symlink() and (not mirror.exists() or mirror.is_file()),
        "Choose a regular recovery file.",
    )
    with staged(root, payload) as primary, staged(root, payload) as backup:
        # A completed forget/reset must never leave a recoverable older version.
        # Stage both files first so disk-full and failed reads preserve both copies.
        if destructive:
            mirror.unlink(missing_ok=True)
        os.replace(primary, root / "profile.json")
        try:
            os.replace(backup, mirror)
        except OSError:
            # The primary rename is the commit point. Retrying the command (e.g.
            # undo) would apply it twice. Tell the caller exactly what happened.
            print(
                "Saved the profile. Recovery copy unavailable or out of date until the next write.",
                file=sys.stderr,
            )


def current(root):
    path = root / "profile.json"
    if not path.exists() and not path.is_symlink() and not (root / "recovery.json").exists():
        return empty()
    try:
        return load(path)
    except (OSError, TypeError, ValueError) as e:
        raise ValueError("Unreadable profile. Inspect the recovery copy with 'recover'.") from e


def inspect():
    root = directory()
    if not root.exists() and not root.is_symlink():
        return empty()
    require(root.is_dir() and not root.is_symlink(), "Choose a private profile directory.")
    # A caller may have allocated an empty directory for a trial. A lookup
    # alone should not even create a lock file in that directory.
    if not any(
        p.exists() or p.is_symlink() for p in (root / "profile.json", root / "recovery.json")
    ):
        return empty()
    with locked(root):
        return current(root)


def change(action, *, mode="record"):
    """A callback sees the latest state under the lock. Failures leave it unchanged."""
    root = directory()
    with locked(root):
        for tmp in root.glob(".iris-memory-*.tmp"):
            if tmp.is_file() and not tmp.is_symlink():
                tmp.unlink()
        if mode == "recover":
            state = load(root / "recovery.json")
        elif mode == "reset":
            state = empty()
        else:
            state = current(root)
        before = {k: deepcopy(state[k]) for k in TABLES}
        result = action(state)
        if mode == "record" and any(before[k] != state[k] for k in TABLES):
            state["undo"] = state["undo"][-7:] + [before]
        if mode == "forget":
            state["undo"].clear()
        state["revision"] += 1
        write(root, state, destructive=mode in ("forget", "reset"))
        return result


def forget(state, ids):
    for uid in set(ids):
        found = False
        for table in TABLES:
            if uid in state[table]:
                del state[table][uid]
                found = True
                break
        require(found, f"Unknown ID {uid}.")
    state["votes"] = {k: vote for k, vote in state["votes"].items() if vote["reference"] not in ids}
    return {"forgotten": ids, "undo_cleared": True}
