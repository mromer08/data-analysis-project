"""Verificación final de inmutabilidad del RAW: SHA-256 de los 132 CSV contra el manifiesto (solo lectura)."""
import hashlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
man = json.loads((BASE / 'manifiestos' / 'manifiesto_raw_132.json').read_text(encoding='utf-8'))
raw = (BASE / '..' / 'Descomprimidos').resolve()
def sha(a):
    h = hashlib.sha256()
    with open(raw / a['archivo'], 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return a['archivo'], h.hexdigest() == a['sha256']
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(sha, man['archivos']))
ok = sum(1 for _, v in res if v)
print(json.dumps({'archivos': len(res), 'sha256_iguales_al_manifiesto': ok, 'distintos': [a for a, v in res if not v]}))
sys.exit(0 if ok == len(res) else 1)
