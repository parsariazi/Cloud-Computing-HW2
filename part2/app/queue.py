"""Queue stored as one name per line with file locking."""

from __future__ import annotations

import fcntl
import os
import tempfile
from pathlib import Path


def join(path: str | Path, name: str) -> int:
    """Append one person and return the ticket number."""
    stripped_name = name.strip()

    if (
        not stripped_name
        or len(stripped_name) > 40
        or "\n" in name
        or "\r" in name
    ):
        raise ValueError("Invalid name")

    queue_path = Path(path)
    queue_path.parent.mkdir(parents=True, exist_ok=True)

    lock_path = queue_path.with_name("queue.lock")

    with lock_path.open("a", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)

        if queue_path.exists():
            names = queue_path.read_text(
                encoding="utf-8"
            ).splitlines()
        else:
            names = []

        ticket = len(names) + 1

        with queue_path.open("a", encoding="utf-8") as file:
            file.write(stripped_name + "\n")

        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    return ticket


def take(path: str | Path) -> str:
    """Remove and return the first name."""
    queue_path = Path(path)
    queue_path.parent.mkdir(parents=True, exist_ok=True)

    lock_path = queue_path.with_name("queue.lock")

    with lock_path.open("a", encoding="utf-8") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)

        if not queue_path.exists():
            raise LookupError("Queue is empty")

        names = queue_path.read_text(
            encoding="utf-8"
        ).splitlines()
        names = [name for name in names if name]

        if not names:
            raise LookupError("Queue is empty")

        first_name = names.pop(0)
        temp_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=queue_path.parent,
                prefix=".queue-",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)
                temp_file.write(
                    "".join(name + "\n" for name in names)
                )

            os.replace(temp_path, queue_path)

        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    return first_name