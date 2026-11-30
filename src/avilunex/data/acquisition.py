"""Verify and extract the pinned ChickenDet release."""

import hashlib
import shutil
import stat
import zipfile
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory


def acquire(archive: Path, raw: Path, expected_md5: str) -> dict:
    with archive.open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
    if md5 != expected_md5:
        raise ValueError(f"Archive MD5 mismatch: {md5}")

    with zipfile.ZipFile(archive) as source:
        entries = {}
        for item in source.infolist():
            name = item.filename.rstrip("/")
            path = PureWindowsPath(name)
            parts = name.split("/")
            if (
                path.anchor
                or "\\" in name
                or any(
                    part in {"", ".", ".."}
                    or part.endswith((".", " "))
                    or ":" in part
                    or PureWindowsPath(part).is_reserved()
                    for part in parts
                )
                or stat.S_ISLNK(item.external_attr >> 16)
                or name.casefold() in entries
            ):
                raise ValueError(f"Unsafe or colliding ZIP member: {item.filename}")
            entries[name.casefold()] = item
        files = [item for item in entries.values() if not item.is_dir()]
        size = sum(item.file_size for item in files)
        if not raw.exists():
            if shutil.disk_usage(raw.parent).free < size + 256 * 1024**2:
                raise ValueError("Insufficient disk space to extract archive")
            with TemporaryDirectory(dir=raw.parent) as temporary:
                staged = Path(temporary) / "release"
                staged.mkdir()
                source.extractall(staged)
                staged.rename(raw)
        return {
            "md5": md5,
            "archive_bytes": archive.stat().st_size,
            "raw_bytes": size,
            "files": {item.filename: item.CRC for item in files},
        }
