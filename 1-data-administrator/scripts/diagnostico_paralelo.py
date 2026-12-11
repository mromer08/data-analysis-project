#!/usr/bin/env python3
"""Se ejecuta el mismo diagnóstico con lectura concurrente por archivo."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import multiprocessing
from pathlib import Path
import sqlite3
import tempfile

import diagnostico
from catalogo import read_definitions


def worker(payload):
    source, file_id, scratch, definitions = payload
    db_path = Path(scratch)/f'{file_id}.sqlite'
    trace_path = Path(scratch)/f'{file_id}.csv.gz'
    db = sqlite3.connect(db_path)
    try:
        db.execute('PRAGMA journal_mode=OFF')
        db.execute('PRAGMA synchronous=OFF')
        db.execute('CREATE TABLE registros(huella BLOB,clave TEXT,archivo TEXT,registro INTEGER)')
        with gzip.open(trace_path,'wt',encoding='utf-8',newline='',compresslevel=1) as stream:
            result = diagnostico.process_file(Path(source),file_id,db,csv.writer(stream),definitions)
    finally:
        db.close()
    return result, str(db_path), str(trace_path)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir',type=Path,default=Path('data'))
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--start-year',type=int,default=2011)
    p.add_argument('--end-year',type=int,default=2021)
    p.add_argument('--workers',type=int,default=4)
    args=p.parse_args(argv)
    if not 1<=args.workers<=8:
        p.error('La concurrencia debe estar comprendida entre 1 y 8 procesos.')
    source=args.data_dir.resolve()
    output=args.output_dir.resolve()
    if output==source or source in output.parents:
        p.error('La salida debe estar separada de las fuentes.')
    if output.exists() and any(output.iterdir()):
        p.error('La salida debe estar vacía para preservar ejecuciones anteriores.')
    files=sorted(source.glob('*.csv'))
    if not files:
        p.error('No se encontraron CSV.')
    definitions=read_definitions(source/'readme.html')
    output.parent.mkdir(parents=True,exist_ok=True)
    original=diagnostico.process_file
    context=multiprocessing.get_context('spawn')
    with tempfile.TemporaryDirectory(prefix='lectura_concurrente_',dir=output.parent) as scratch:
        with ProcessPoolExecutor(max_workers=args.workers,mp_context=context) as executor:
            futures={str(path.resolve()):executor.submit(worker,(str(path.resolve()),f'F{i:03}',scratch,definitions))
                     for i,path in enumerate(files,1)}

            def consume(path,file_id,db,trace,expected_fields):
                result,db_path,trace_path=futures[str(path.resolve())].result()
                db.execute('ATTACH DATABASE ? AS parcial',(db_path,))
                try:
                    db.execute('INSERT INTO registros SELECT * FROM parcial.registros')
                    db.commit()
                finally:
                    db.execute('DETACH DATABASE parcial')
                with gzip.open(trace_path,'rt',newline='',encoding='utf-8') as stream:
                    trace.writerows(csv.reader(stream))
                Path(db_path).unlink()
                Path(trace_path).unlink()
                return result

            diagnostico.process_file=consume
            try:
                return diagnostico.main(['--data-dir',str(args.data_dir),
                    '--output-dir',str(args.output_dir),'--start-year',str(args.start_year),
                    '--end-year',str(args.end_year)])
            finally:
                diagnostico.process_file=original


if __name__=='__main__':
    main()
