"""Tarea 5 – RPA: Buscar un tema en 4 buscadores y descargar PDFs.

Uso:
  python main.py --topic "energías renovables" --max-per-engine 5 --headless

Salida:
  outputs/<timestamp>_<topic_sanitized>/
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
from pathlib import Path
from typing import Dict, List

import pandas as pd

from rpa_pdf_searcher.download import download_pdf
from rpa_pdf_searcher.engines import ENGINE_SPECS, collect_pdf_links
from rpa_pdf_searcher.utils import make_driver, sanitize_slug, write_log


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="RPA: buscar PDFs en 4 buscadores")
    p.add_argument("--topic", required=True, help="Tema a investigar")
    p.add_argument(
        "--max-per-engine",
        type=int,
        default=5,
        help="Máximo de PDFs por buscador (default: 5)",
    )
    p.add_argument(
        "--out",
        default="outputs",
        help="Carpeta base de salida (default: outputs)",
    )
    p.add_argument(
        "--headless",
        action="store_true",
        help="Ejecuta el navegador en modo headless",
    )
    p.add_argument(
        "--delay",
        type=float,
        default=1.5,
        help="Segundos de espera entre acciones (default: 1.5)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    topic = args.topic.strip()
    timestamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    out_root = Path(args.out) / f"{timestamp}_{sanitize_slug(topic)}"
    out_root.mkdir(parents=True, exist_ok=True)
    log_path = out_root / "logs.txt"
    write_log(log_path, f"Tema: {topic}")

    driver = make_driver(headless=args.headless)

    rows: List[Dict[str, str]] = []
    try:
        for engine_name, spec in ENGINE_SPECS.items():
            engine_dir = out_root / engine_name
            engine_dir.mkdir(parents=True, exist_ok=True)
            query = spec.build_query(topic)
            write_log(log_path, f"\n[{engine_name}] Query: {query}")

            try:
                urls = collect_pdf_links(
                    driver=driver,
                    engine_name=engine_name,
                    query=query,
                    max_links=args.max_per_engine,
                    delay=args.delay,
                )
            except Exception as e:
                write_log(log_path, f"[{engine_name}] ERROR al buscar: {e}")
                rows.append(
                    {
                        "engine": engine_name,
                        "query": query,
                        "url": "",
                        "downloaded": "false",
                        "filepath": "",
                        "status": f"SEARCH_ERROR: {type(e).__name__}",
                    }
                )
                continue

            write_log(log_path, f"[{engine_name}] Links encontrados: {len(urls)}")

            for i, url in enumerate(urls, start=1):
                status = ""
                filepath = ""
                downloaded = False
                try:
                    prefix = f"{i:03d}"
                    filepath = download_pdf(url=url, out_dir=engine_dir, prefix=prefix)
                    downloaded = filepath != ""
                    status = "OK" if downloaded else "NOT_PDF_OR_EMPTY"
                except Exception as e:
                    status = f"DOWNLOAD_ERROR: {type(e).__name__}"
                    write_log(log_path, f"[{engine_name}] ERROR descarga {url}: {e}")

                rows.append(
                    {
                        "engine": engine_name,
                        "query": query,
                        "url": url,
                        "downloaded": str(downloaded).lower(),
                        "filepath": filepath,
                        "status": status,
                    }
                )

    finally:
        driver.quit()

    # Guardar resultados
    df = pd.DataFrame(rows)
    csv_path = out_root / "results.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8")

    write_log(log_path, f"\nFin. Reporte: {csv_path}")
    print(f"Listo. Resultados en: {out_root}")


if __name__ == "__main__":
    main()
