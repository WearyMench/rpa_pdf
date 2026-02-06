# Tarea 5 – RPA en Grupo (Buscadores → PDFs)

Este proyecto automatiza la búsqueda de **PDFs** sobre un tema en **4 buscadores** y descarga los primeros resultados.

## Qué hace

1. Recibe un **tema** (texto) desde consola.
2. Busca en 4 motores: **Bing, DuckDuckGo, Yahoo, Startpage**.
3. Usa el operador `filetype:pdf` y/o filtra por enlaces que terminan en `.pdf`.
4. Extrae links de resultados con Selenium.
5. Verifica que sean PDFs (por extensión o por `Content-Type`).
6. Descarga a carpetas por buscador y genera un reporte CSV.

> Nota: En algunos entornos, los buscadores pueden activar CAPTCHA o bloquear automatizaciones. El programa sigue con los demás motores y registra el error.

---

## Requisitos

- Python 3.10+
- Google Chrome (recomendado)
- Acceso a internet

Instalación de dependencias:

```bash
pip install -r requirements.txt
```

---

## Cómo ejecutar

Ejemplo (tema: “energías renovables”):

```bash
python main.py --topic "energías renovables" --max-per-engine 5 --headless
```

Parámetros útiles:

- `--topic` (obligatorio): tema a investigar
- `--max-per-engine`: cantidad de PDFs a descargar por buscador (default: 5)
- `--headless`: ejecuta Chrome en modo sin interfaz (recomendado para demo grabada)
- `--out`: carpeta de salida (default: `outputs/`)

---

## Salidas

Se crea esta estructura:

```
outputs/
  2026-02-06_123045_energias_renovables/
    results.csv
    logs.txt
    bing/
      001_<hash>.pdf
      ...
    duckduckgo/
    yahoo/
    startpage/
```

`results.csv` incluye: `engine, query, url, downloaded, filepath, status`.

---

## Ética y buenas prácticas

- Respeta los términos de uso del sitio.
- Baja la frecuencia (`--delay`) si notas bloqueos.
- Usa esta automatización solo para fines académicos/legítimos.
