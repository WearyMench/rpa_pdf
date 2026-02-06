from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional

import requests


def _safe_filename(prefix: str, url: str, ext: str = "pdf") -> str:
    h = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}_{h}.{ext}"


def _looks_like_pdf(url: str) -> bool:
    u = url.lower()
    return u.endswith(".pdf") or ".pdf?" in u or "application/pdf" in u


def _head_content_type(url: str, timeout: int = 15) -> Optional[str]:
    try:
        r = requests.head(url, allow_redirects=True, timeout=timeout)
        return r.headers.get("Content-Type")
    except Exception:
        return None


def download_pdf(url: str, out_dir: Path, prefix: str = "001") -> str:
    """Descarga un PDF si parece serlo.

    Devuelve la ruta del archivo descargado (string), o "" si no se descargó.
    """
    out_dir.mkdir(parents=True, exist_ok=True)

    # Validación rápida
    ctype = _head_content_type(url)
    if ctype and "pdf" not in ctype.lower() and not _looks_like_pdf(url):
        return ""

    filename = _safe_filename(prefix=prefix, url=url, ext="pdf")
    path = out_dir / filename

    with requests.get(url, stream=True, allow_redirects=True, timeout=30) as r:
        r.raise_for_status()
        ctype2 = r.headers.get("Content-Type", "")
        if "pdf" not in ctype2.lower() and not _looks_like_pdf(url):
            return ""

        with path.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 64):
                if chunk:
                    f.write(chunk)

    # Verificación mínima de tamaño
    if path.stat().st_size < 1024:  # <1KB normalmente no es un PDF real
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass
        return ""

    return str(path)
