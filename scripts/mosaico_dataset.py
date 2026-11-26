"""
Genera un mosaico (hoja de contacto) de todas las imágenes de una carpeta,
con la misma función generar_mosaico de sam3_recortar_dataset.py.

Uso:
    python scripts/mosaico_dataset.py datos/raw/televisor -o datos/salida/mosaico_dataset.jpg
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sam3_recortar_dataset import generar_mosaico, listar_imagenes  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada", type=Path, help="Carpeta con las imágenes")
    ap.add_argument("-o", "--salida", type=Path, required=True, help="Archivo .jpg del mosaico")
    ap.add_argument("--lado", type=int, default=128, help="Tamaño de cada miniatura en px")
    ap.add_argument("--columnas", type=int, default=12)
    args = ap.parse_args()

    rutas = listar_imagenes(args.entrada, recursivo=False)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    generar_mosaico(rutas, args.salida, lado=args.lado, columnas=args.columnas, maximo=len(rutas))
    print(f"Mosaico de {len(rutas)} imágenes en {args.salida}")


if __name__ == "__main__":
    main()
