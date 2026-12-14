import argparse
import hashlib
import json
import re
from pathlib import Path

VERSION = "0.1.0"

def verificar(manifiesto):
    manifiesto = Path(manifiesto).resolve()
    raiz = manifiesto.parent
    resultados = {}
    vistos = set()

    for linea in manifiesto.read_text().splitlines():
        m = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", linea)

        if not m:
            raise ValueError("FORMATO_INVALIDO")

        esperado, nombre = m.groups()
        ruta = raiz / nombre

        if Path(nombre).is_absolute() or ".." in Path(nombre).parts:
            raise ValueError("RUTA_NO_AUTORIZADA")

        archivo = ruta.resolve()

        if not archivo.is_relative_to(raiz):
            raise ValueError("RUTA_EXTERNA")

        if archivo in vistos:
            raise ValueError("ARCHIVO_DUPLICADO")

        vistos.add(archivo)

        if not archivo.is_file():
            resultados[nombre] = "NO_LOCALIZADO"
            continue

        with archivo.open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()

        resultados[nombre] = (
            "OK" if actual == esperado.lower()
            else "ALTERADO"
        )

    if not resultados:
        raise ValueError("MANIFIESTO_VACIO")

    aprobados = sum(v == "OK" for v in resultados.values())

    return {
        "ecosistema": "TEL4VIVsempty",
        "herramienta": "M4NIFESTO",
        "version": VERSION,
        "archivos": len(resultados),
        "aprobados": aprobados,
        "integridad": "OK" if aprobados == len(resultados) else "FALLIDA",
        "resultados": resultados,
        "autenticidad": "NO_DETERMINADA",
        "revision_humana": True,
        "publicacion": False,
        "accion_automatica": False
    }

def main():
    p = argparse.ArgumentParser(
        description="TEL4VIVsempty | M4NIFESTO"
    )
    p.add_argument("--version", action="version", version=VERSION)
    p.add_argument("manifiesto", type=Path)
    args = p.parse_args()

    try:
        r = verificar(args.manifiesto)
        print(json.dumps(r, indent=2))
        return 0 if r["integridad"] == "OK" else 1
    except (ValueError, OSError) as e:
        p.exit(1, f"ERROR: {e}\n")

if __name__ == "__main__":
    raise SystemExit(main())
