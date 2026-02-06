from __future__ import annotations

import re
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options


def sanitize_slug(text: str, max_len: int = 40) -> str:
    """Convierte un texto a un slug seguro para carpetas."""
    s = text.strip().lower()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^a-z0-9_ñáéíóúü]", "", s)
    return s[:max_len] if len(s) > max_len else s


def write_log(log_path: Path, msg: str) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def make_driver(headless: bool = True) -> webdriver.Chrome:
    """Crea un ChromeDriver con opciones razonables para automatización."""
    opts = Options()
    if headless:
        # "new" evita warning en versiones recientes
        opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1280,720")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--lang=es-ES")
    opts.add_argument("--log-level=3")  # solo errores críticos (menos ruido en consola)
    opts.add_experimental_option("excludeSwitches", ["enable-logging"])
    opts.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    # Selenium 4 usa su propio Selenium Manager para descargar chromedriver
    driver = webdriver.Chrome(options=opts)
    driver.set_page_load_timeout(30)
    return driver
