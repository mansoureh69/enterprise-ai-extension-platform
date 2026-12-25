"""Private temporary storage for uploads (framework-free, ADR-010).

Routes depend on the `UploadStore` protocol only; they never see a temp path.
"""

import os
import stat
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager, suppress
from pathlib import Path
from typing import BinaryIO, Protocol

from document_intelligence_ai.config import ConfigError
from document_intelligence_ai.errors import FileTooLarge
from document_intelligence_ai.logging_config import get_logger

CHUNK_SIZE = 64 * 1024
HEAD_BYTES = 8
FILE_PREFIX = "docintel-upload-"
DEFAULT_DIR_NAME = "document-intelligence-ai-uploads"

logger = get_logger("upload_storage")


class StoredUpload(Protocol):
    @property
    def head(self) -> bytes: ...

    @property
    def size(self) -> int: ...

    @property
    def modified_at(self) -> float: ...

    def apply[T](self, fn: Callable[[Path], T]) -> T: ...


class UploadStore(Protocol):
    def save(
        self, stream: BinaryIO, max_bytes: int
    ) -> AbstractContextManager[StoredUpload]: ...

    def sweep(self, older_than: float) -> int: ...


class _StoredFile:
    __slots__ = ("_path", "head", "modified_at", "size")

    def __init__(self, path: Path, head: bytes, size: int, modified_at: float) -> None:
        self._path = path
        self.head = head
        self.size = size
        self.modified_at = modified_at

    def apply[T](self, fn: Callable[[Path], T]) -> T:
        return fn(self._path)


class TempDirUploadStore:
    """Stores each upload as a random-named 0600 file in one private 0700 dir."""

    def __init__(self, directory: Path | None = None) -> None:
        self._dir = directory or Path(tempfile.gettempdir()) / DEFAULT_DIR_NAME
        self._ensured = False

    def ensure_directory(self) -> None:
        """Create the directory if needed, then refuse one we do not own privately.

        Raises ConfigError (startup) for a symlink, a non-directory, or on POSIX a
        directory owned by another user or accessible to group/others.
        """
        with suppress(FileExistsError):  # a non-directory is rejected below
            self._dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        info = self._dir.lstat()
        private = stat.S_ISDIR(info.st_mode)
        if private and sys.platform != "win32":
            private = info.st_uid == os.geteuid() and info.st_mode & 0o077 == 0
        if not private:
            raise ConfigError(
                "Invalid configuration: DOCINTEL_UPLOAD_TMP_DIR is not a private "
                "directory owned by the service user"
            )
        self._ensured = True

    @contextmanager
    def save(self, stream: BinaryIO, max_bytes: int) -> Iterator[StoredUpload]:
        """Copy `stream` in chunks, failing at the first byte over `max_bytes`.

        The file is always removed on exit, whatever happens inside the block.
        """
        if not self._ensured:  # the app lifespan normally did this at startup
            self.ensure_directory()
        fd, name = tempfile.mkstemp(prefix=FILE_PREFIX, dir=self._dir)
        path = Path(name)
        try:
            head = b""
            size = 0
            with os.fdopen(fd, "wb") as out:
                while chunk := stream.read(CHUNK_SIZE):
                    size += len(chunk)
                    if size > max_bytes:
                        raise FileTooLarge()
                    if len(head) < HEAD_BYTES:
                        head += chunk[: HEAD_BYTES - len(head)]
                    out.write(chunk)
                out.flush()
                written = os.fstat(out.fileno())
            yield _StoredFile(path, head, written.st_size, written.st_mtime)
        finally:
            _remove(path)

    def sweep(self, older_than: float) -> int:
        """Delete our regular files older than `older_than` seconds; return count.

        No recursion, no symlink following, entries without our prefix ignored.
        """
        cutoff = time.time() - older_than
        removed = 0
        try:
            entries = os.scandir(self._dir)
        except FileNotFoundError:
            return 0
        with entries:
            for entry in entries:
                if not entry.name.startswith(FILE_PREFIX):
                    continue
                try:
                    entry_stat = entry.stat(follow_symlinks=False)
                    if (
                        stat.S_ISREG(entry_stat.st_mode)
                        and entry_stat.st_mtime < cutoff
                    ):
                        os.unlink(entry.path)
                        removed += 1
                except OSError:
                    logger.warning("upload_sweep_delete_failed")
        return removed


def _remove(path: Path) -> None:
    try:
        os.unlink(path)
    except OSError:
        # Left for the sweep; never log the name, never mask the request outcome.
        logger.warning("upload_cleanup_failed")
