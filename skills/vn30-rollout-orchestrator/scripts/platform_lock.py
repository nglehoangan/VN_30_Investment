"""Native non-blocking file lease for POSIX and Windows."""

from contextlib import contextmanager
import os


@contextmanager
def exclusive_nonblocking(handle):
    if os.name == "nt":
        import msvcrt

        handle.seek(0)
        if handle.tell() == 0:
            handle.write(b"\0")
            handle.flush()
            handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise BlockingIOError("NATIVE_LOCK_BUSY") from error
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise BlockingIOError("NATIVE_LOCK_BUSY") from error
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
