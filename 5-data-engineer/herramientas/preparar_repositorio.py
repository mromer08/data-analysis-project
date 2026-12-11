"""Prepara la carpeta del componente Data Engineering para el repositorio del equipo (sin commit ni push).

Copia solo código, SQL, configuración de ejemplo, Docker Compose, pruebas, documentación, manifiestos y
evidencias compactas; excluye datos masivos, Parquet, staging, logs, entornos, secretos y config/local.toml.
Uso: python -I herramientas/preparar_repositorio.py <destino>   (p. ej. ..\\entrega_repositorio\\5-data-engineer)
"""
from pathlib import Path
import fnmatch
import hashlib
import json
import shutil
import sys

ORIGEN = Path(__file__).resolve().parents[1]
INCLUIR = ['README.md', 'SEGUIMIENTO.md', '.gitignore', 'ejecutar.py', 'ejecutar_exportar.py', 'requirements.txt',
           'scripts_inventario.py', 'scripts_verificacion_focalizada.py', 'config', 'docker', 'sql', 'src', 'tests',
           'herramientas', 'docs', 'manifiestos', 'resultados/evidencias']
EXCLUIR = ['*.pyc', '__pycache__', 'local.toml', '.env', '*.tmp', '*.log', '*.parquet', '*.gz', '*.zip']
LIMITE_BYTES = 5 * 1024 * 1024          # ningún archivo individual > 5 MB en el repositorio


def excluido(p):
    return any(fnmatch.fnmatch(part, pat) for part in p.parts for pat in EXCLUIR)


def main(destino):
    destino = Path(destino).resolve()
    if destino.exists() and any(destino.iterdir()):
        raise SystemExit(f'{destino} no está vacío: no se sobrescribe')
    manifiesto = []
    for item in INCLUIR:
        src = ORIGEN / item
        archivos = [src] if src.is_file() else [p for p in src.rglob('*') if p.is_file()]
        for a in archivos:
            rel = a.relative_to(ORIGEN)
            if excluido(rel):
                continue
            if a.stat().st_size > LIMITE_BYTES:
                print(f'OMITIDO por tamaño (> 5 MB): {rel}'); continue
            d = destino / rel
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a, d)
            manifiesto.append({'archivo': rel.as_posix(), 'bytes': a.stat().st_size,
                               'sha256': hashlib.sha256(a.read_bytes()).hexdigest()})
    (destino / 'MANIFIESTO_COMPONENTE.json').write_text(json.dumps(manifiesto, ensure_ascii=False, indent=1), encoding='utf-8')
    total = sum(m['bytes'] for m in manifiesto)
    print(json.dumps({'destino': str(destino), 'archivos': len(manifiesto), 'bytes': total}, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1])
