"""
Descarga imágenes de Openverse (licencias abiertas) para armar un dataset.

Uso:
    python descargar_openverse.py "hard hat" -n 120 -o datos/raw/casco
    python descargar_openverse.py "safety vest" -n 120 -o datos/raw/chaleco

Solo usa la librería estándar de Python (no hay que instalar nada).
Guarda también un creditos.csv con autor y licencia de cada imagen.
"""
import argparse
import csv
import json
import os
import time
import urllib.parse
import urllib.request

API = "https://api.openverse.org/v1/images/"
HEADERS = {"User-Agent": "dataset-escolar/1.0 (proyecto de vision artificial)"}
EXTS = {"jpg", "jpeg", "png", "webp"}


def pedir(url, timeout=20, intentos=1):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            if i == intentos - 1:
                raise
            time.sleep(3 * (i + 1))  # espera y reintenta (la API a veces da 504)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("busqueda", help='Texto a buscar, en inglés funciona mejor, ej. "hard hat"')
    ap.add_argument("-n", "--cantidad", type=int, default=120, help="Imágenes a descargar")
    ap.add_argument("-o", "--salida", required=True, help="Carpeta destino")
    ap.add_argument("--anexar", action="store_true",
                    help="Agrega a la carpeta sin borrar lo ya descargado (para juntar varias búsquedas)")
    args = ap.parse_args()

    os.makedirs(args.salida, exist_ok=True)
    creditos_path = os.path.join(args.salida, "creditos.csv")
    vistos = set()
    previas = 0
    if args.anexar and os.path.exists(creditos_path):
        with open(creditos_path, encoding="utf-8") as f:
            filas = list(csv.DictReader(f))
        previas = len(filas)
        vistos = {r["url_original"] for r in filas}
    guardadas = 0
    pagina = 1

    with open(creditos_path, "a" if previas else "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not previas:
            w.writerow(["archivo", "titulo", "autor", "licencia", "url_original"])

        while guardadas < args.cantidad:
            q = urllib.parse.urlencode({"q": args.busqueda, "page": pagina, "page_size": 20})
            try:
                datos = json.loads(pedir(f"{API}?{q}", timeout=30, intentos=4))
            except Exception as e:
                print(f"Se detuvo la búsqueda en la página {pagina}: {e}")
                break
            resultados = datos.get("results", [])
            if not resultados:
                print("No hay más resultados.")
                break

            for r in resultados:
                if guardadas >= args.cantidad:
                    break
                url = r.get("url")
                landing = r.get("foreign_landing_url") or url
                if not url or landing in vistos:
                    continue
                vistos.add(landing)
                ext = (r.get("filetype") or url.rsplit(".", 1)[-1]).lower().split("?")[0]
                if ext not in EXTS:
                    ext = "jpg"
                nombre = f"{previas + guardadas + 1:04d}.{ext}"
                try:
                    contenido = pedir(url)
                    if len(contenido) < 5_000:  # descarta miniaturas o errores
                        continue
                    with open(os.path.join(args.salida, nombre), "wb") as img:
                        img.write(contenido)
                except Exception:
                    continue
                guardadas += 1
                w.writerow([nombre, r.get("title"), r.get("creator"),
                            f'{r.get("license")} {r.get("license_version") or ""}'.strip(),
                            landing])
                print(f"[{guardadas}/{args.cantidad}] {nombre}")

            pagina += 1
            time.sleep(1)  # para no saturar la API

    print(f"\nListo: {guardadas} imágenes en {args.salida}")
    if guardadas < args.cantidad:
        print("Faltaron imágenes: prueba otra búsqueda parecida con la misma carpeta "
              "de salida distinta (ej. 'construction helmet') y júntalas.")


if __name__ == "__main__":
    main()
