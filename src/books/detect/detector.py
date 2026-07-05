from pathlib import Path

import magic

from books.config import get_settings
from books.core.enums import Format
from books.exceptions import FormatDetectionError

_MIME_MAP: dict[str, Format] = {
    "application/pdf": Format.PDF,
    "application/epub+zip": Format.EPUB,
    "image/vnd.djvu": Format.DJVU,
    "application/msword": Format.DOC,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": Format.DOCX,
    "application/rtf": Format.RTF,
    "text/rtf": Format.RTF,
    "text/html": Format.HTML,
}

_EXT_MAP: dict[str, Format] = {f".{fmt.value}": fmt for fmt in Format} | {
    ".markdown": Format.MD,
    ".htm": Format.HTML,
}


def detect_format(path: Path) -> Format:
    mime = magic.from_file(str(path), mime=True)

    if mime in _MIME_MAP:
        return _MIME_MAP[mime]

    head = path.read_bytes()[:4096]

    if mime in ("text/xml", "application/xml") and b"<FictionBook" in head:
        return Format.FB2

    if mime == "text/plain":
        ext = path.suffix.lower()
        if ext in (".md", ".markdown"):
            return Format.MD
        if b"<FictionBook" in head:
            return Format.FB2
        return Format.TXT

    # zip без epub-mime (некоторые epub так определяются)
    if mime == "application/zip" and path.suffix.lower() == ".epub":
        return Format.EPUB

    ext_guess = _EXT_MAP.get(path.suffix.lower())
    if ext_guess is not None:
        return ext_guess

    if get_settings().tika_enabled:
        fmt = _detect_via_tika(path)
        if fmt is not None:
            return fmt

    raise FormatDetectionError(f"Не удалось определить формат: {path} (mime={mime})")


def _detect_via_tika(path: Path) -> Format | None:
    """Fallback через Apache Tika server (tika_url). Требует Java."""
    import httpx

    resp = httpx.put(
        f"{get_settings().tika_url}/detect/stream",
        content=path.read_bytes(),
        timeout=30,
    )
    resp.raise_for_status()
    return _MIME_MAP.get(resp.text.strip())
