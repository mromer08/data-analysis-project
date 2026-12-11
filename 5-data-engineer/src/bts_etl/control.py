"""Control de ejecución: identificador de corrida, bitácora de eventos, idempotencia y recuperación.

Persistencia en archivos (JSON Lines) para funcionar sin base de datos. Cuando PostgreSQL esté
disponible, las mismas entidades se cargan en el esquema `control` (sql/ddl/02_control.sql).
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import platform
import secrets
import shutil
import sys
import traceback

from . import VERSION_CODIGO


def ahora():
    return datetime.now(timezone.utc).isoformat()


def nuevo_id_ejecucion():
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + secrets.token_hex(3)


def sha256_archivo(ruta, bloque=8 * 1024 * 1024):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(bloque), b''):
            h.update(b)
    return h.hexdigest()


# Módulos que determinan el contenido del staging (v3: la huella ya no incluye módulos de carga,
# curado o exportación, para que cambiar esas capas no obligue a re-generar el staging).
MODULOS_STAGING = ('__init__.py', 'calidad.py', 'control.py', 'esquema.py', 'extraccion.py',
                   'inventario.py', 'pipeline.py')


def sha256_codigo():
    """Huella del código que produce el staging: forma parte de la clave de idempotencia."""
    h = hashlib.sha256()
    for p in sorted(Path(__file__).parent / m for m in MODULOS_STAGING):
        h.update(p.name.encode()); h.update(p.read_bytes())
    return h.hexdigest()


def memoria_pico_proceso():
    """Pico de memoria residente del proceso en bytes (Windows: PeakWorkingSetSize; POSIX: ru_maxrss)."""
    try:
        if sys.platform == 'win32':
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD),
                            ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                            ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                            ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                            ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]
            c = PMC(); c.cb = ctypes.sizeof(PMC)
            k32 = ctypes.WinDLL('kernel32'); psapi = ctypes.WinDLL('psapi')
            k32.GetCurrentProcess.restype = wintypes.HANDLE
            psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
            if psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb):
                return int(c.PeakWorkingSetSize)
            return None
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    except Exception:
        return None


def escribir_json_atomico(ruta, obj):
    ruta = Path(ruta)
    tmp = ruta.with_name(ruta.name + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, ruta)


class Bitacora:
    def __init__(self, dir_control, id_ejecucion):
        self.dir = Path(dir_control)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.id = id_ejecucion

    def _append(self, nombre, obj):
        with open(self.dir / nombre, 'a', encoding='utf-8') as f:
            f.write(json.dumps(obj, ensure_ascii=False) + '\n')
            f.flush(); os.fsync(f.fileno())

    def ejecucion(self, estado, **extra):
        self._append('ejecuciones.jsonl', {'id_ejecucion': self.id, 'estado': estado, 'momento_utc': ahora(),
                                           'version_codigo': VERSION_CODIGO, 'python': platform.python_version(),
                                           **extra})

    def evento(self, periodo, estado, **extra):
        self._append('eventos_archivo.jsonl', {'id_ejecucion': self.id, 'periodo': periodo, 'estado': estado,
                                               'momento_utc': ahora(), **extra})

    def error(self, periodo, exc):
        self.evento(periodo, 'fallido', error=f'{type(exc).__name__}: {exc}',
                    traza=''.join(traceback.format_exception(exc))[-4000:])


def clave_idempotencia(sha_fuente, version_reglas, sha_codigo, version_config):
    return hashlib.sha256('|'.join([sha_fuente, version_reglas, sha_codigo, version_config]).encode()).hexdigest()


def artefactos_integros(dir_periodo, verificar_sha=True):
    """True si _EXITO.json existe y todos sus artefactos coinciden en tamaño y SHA-256."""
    marca = Path(dir_periodo) / '_EXITO.json'
    if not marca.exists():
        return None
    try:
        m = json.loads(marca.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return None
    for nombre, info in m.get('artefactos', {}).items():
        p = Path(dir_periodo) / nombre
        if not p.exists() or p.stat().st_size != info['bytes']:
            return None
        if verificar_sha and sha256_archivo(p) != info['sha256']:
            return None
    return m


def ya_procesado(dir_periodo, clave, verificar_sha=True):
    """True si existe un resultado exitoso con la misma clave y artefactos íntegros (tamaño + SHA-256)."""
    m = artefactos_integros(dir_periodo, verificar_sha)
    return m is not None and m.get('clave_idempotencia') == clave


MARCA_TMP = '.tmp-'      # resultado en construcción: siempre descartable
MARCA_OLD = '.old-'      # versión anterior apartada durante la publicación: se restaura si hace falta


def limpiar_temporales(dir_staging):
    """Recuperación tras una interrupción.
    - `periodo=X.tmp-*`: corrida no publicada → se elimina.
    - `periodo=X.old-*`: versión previa apartada. Si `periodo=X` no existe o no es íntegro, la publicación
      se cortó entre los dos renombrados → se RESTAURA la versión anterior; si `periodo=X` es íntegro, se elimina.
    Devuelve la lista de acciones realizadas."""
    acciones = []
    d = Path(dir_staging)
    if not d.exists():
        return acciones
    for p in sorted(d.iterdir()):
        if p.is_dir() and MARCA_TMP in p.name:
            shutil.rmtree(p)
            acciones.append(f'eliminado:{p.name}')
    for p in sorted(d.iterdir()):
        if p.is_dir() and MARCA_OLD in p.name:
            final = d / p.name.split(MARCA_OLD)[0]
            if final.exists() and artefactos_integros(final, verificar_sha=False) is not None:
                shutil.rmtree(p)
                acciones.append(f'eliminado:{p.name}')
            else:
                if final.exists():
                    shutil.rmtree(final)
                os.replace(p, final)
                acciones.append(f'restaurado:{p.name}->{final.name}')
    return acciones


def publicar_atomico(dir_tmp, dir_final, _fallo_entre_renombrados=False):
    """Reemplaza el resultado de un periodo. Secuencia: final → .old-, tmp → final, borrar .old-.
    Si se interrumpe entre ambos renombrados, `limpiar_temporales` restaura `.old-`.
    `_fallo_entre_renombrados` solo existe para la prueba automática de esa interrupción."""
    dir_tmp, dir_final = Path(dir_tmp), Path(dir_final)
    viejo = None
    if dir_final.exists():
        viejo = dir_final.with_name(dir_final.name + MARCA_OLD + secrets.token_hex(3))
        os.replace(dir_final, viejo)
    if _fallo_entre_renombrados:
        raise RuntimeError('interrupción simulada durante la publicación')
    os.replace(dir_tmp, dir_final)
    if viejo is not None:
        shutil.rmtree(viejo)
