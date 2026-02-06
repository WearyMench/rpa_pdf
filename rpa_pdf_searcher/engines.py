from __future__ import annotations

import time
import urllib.parse
from dataclasses import dataclass
from typing import Dict, List

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver


@dataclass(frozen=True)
class EngineSpec:
    name: str
    base_url: str
    query_param: str
    # CSS selectors para capturar links de resultados
    result_selectors: List[str]

    def build_query(self, topic: str) -> str:
        # Muchos buscadores aceptan filetype:pdf; si alguno no, el filtro .pdf sigue ayudando.
        return f"{topic} filetype:pdf"

    def build_url(self, query: str) -> str:
        q = urllib.parse.quote_plus(query)
        return f"{self.base_url}?{self.query_param}={q}"


ENGINE_SPECS: Dict[str, EngineSpec] = {
    "bing": EngineSpec(
        name="Bing",
        base_url="https://www.bing.com/search",
        query_param="q",
        result_selectors=["li.b_algo h2 a", "a[href$='.pdf']"],
    ),
    "duckduckgo": EngineSpec(
        name="DuckDuckGo",
        base_url="https://duckduckgo.com/",
        query_param="q",
        # DDG cambia con frecuencia; dejamos varios selectores de fallback
        result_selectors=[
            "a[data-testid='result-title-a']",
            "a.result__a",
            "a[href$='.pdf']",
        ],
    ),
    "yahoo": EngineSpec(
        name="Yahoo",
        base_url="https://search.yahoo.com/search",
        query_param="p",
        result_selectors=["h3.title a", "a[href$='.pdf']"],
    ),
    "startpage": EngineSpec(
        name="Startpage",
        base_url="https://www.startpage.com/sp/search",
        query_param="query",
        result_selectors=[
            "a.w-gl__result-title",
            "a.result-link",
            "a[href$='.pdf']",
        ],
    ),
}


def _extract_links(driver: WebDriver, selectors: List[str], limit: int) -> List[str]:
    urls: List[str] = []
    seen = set()

    for css in selectors:
        elems = driver.find_elements(By.CSS_SELECTOR, css)
        for e in elems:
            href = e.get_attribute("href")
            if not href:
                continue
            # Evitar links internos/anchors
            if href.startswith("javascript:") or href.startswith("#"):
                continue
            if href in seen:
                continue
            seen.add(href)
            urls.append(href)
            if len(urls) >= limit:
                return urls
    return urls


def collect_pdf_links(
    driver: WebDriver,
    engine_name: str,
    query: str,
    max_links: int = 5,
    delay: float = 1.5,
) -> List[str]:
    """Abre el buscador, busca y devuelve hasta max_links URLs candidatas."""
    spec = ENGINE_SPECS[engine_name]
    url = spec.build_url(query)

    driver.get(url)
    time.sleep(delay)

    # Espera a que carguen resultados (mejor esfuerzo; algunos sitios cambian)
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "a"))
        )
    except Exception:
        pass

    links = _extract_links(driver, spec.result_selectors, limit=max_links * 4)

    # Filtrar candidatos a PDF: termina en .pdf o contiene "pdf" en querystring
    pdf_like: List[str] = []
    for u in links:
        low = u.lower()
        if low.endswith(".pdf") or ".pdf?" in low or "filetype=pdf" in low:
            pdf_like.append(u)
        # Algunos resultados apuntan a redirecciones; se intentará validar en descarga.
        elif "pdf" in low:
            pdf_like.append(u)

        if len(pdf_like) >= max_links:
            break

    return pdf_like[:max_links]
