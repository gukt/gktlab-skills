"""Write only after a fresh preview. Cooperating writers lock the parent directory."""

import os
import stat
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def locked(directory):
    try:
        import fcntl
    except ImportError:
        raise RuntimeError("writes require POSIX flock") from None
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def publish(path, data, previous=None):
    """Atomic no-clobber creation or replacement of a checked snapshot."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            if previous is not None:
                info = path.lstat()
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or path.read_bytes() != previous:
                    raise ValueError(f"changed or linked file: {path}")
                os.fchmod(f.fileno(), stat.S_IMODE(info.st_mode))
            os.fsync(f.fileno())
            if previous is None:
                os.link(tmp, path)
            else:
                os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def assignments(items):
    result = {}
    for item in items:
        key, sep, value = item.partition("=")
        key = key.strip()
        if (
            not sep
            or not key
            or not value.strip()
            or key in result
            or len(item.splitlines()) != 1
            or item.endswith(("\n", "\r"))
        ):
            raise ValueError(f"expected unique key=value: {item!r}")
        result[key] = value.strip()
    return result
