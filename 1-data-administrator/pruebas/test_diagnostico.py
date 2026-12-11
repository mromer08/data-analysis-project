"""Pruebas de reglas sensibles y de integración con casos controlados."""

import contextlib
import csv
import gzip
import io
from pathlib import Path
import sys
import tempfile
import unittest
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from catalogo import SPANISH, HOURS, TEXT, FLAGS
from diagnostico import (main, column_profile, quantile, context_of,
                         delay_consistent, valid_hour, sha_file, Checks, numeric_checks)
from generar_documentacion import make_documents
from verificar_entrega import verify
from localizar_incidencias import locate
from actualizar_documentacion import update
from validar_actualizacion import validate
from detallar_claves_incompletas import detail
from collections import Counter


class DiagnosticTests(unittest.TestCase):
    def test_delay_signs_and_threshold(self):
        self.assertTrue(delay_consistent('-6', '0', '0'))
        self.assertTrue(delay_consistent('15', '15', '1'))
        self.assertFalse(delay_consistent('15', '15', '0'))
        self.assertIsNone(delay_consistent('', '', ''))
        self.assertIsNone(delay_consistent('NaN', '0', '0'))

    def test_context_and_midnight(self):
        self.assertEqual(context_of('0.00','1.00'), 'desviado')
        self.assertEqual(context_of('1','1'), 'cancelado_y_desviado')
        self.assertEqual(context_of('','0'), 'estado_indeterminado')
        self.assertTrue(valid_hour('2400'))
        self.assertTrue(valid_hour('0000'))
        self.assertFalse(valid_hour('2401'))
        self.assertFalse(valid_hour('1260'))
        self.assertFalse(valid_hour('900'))

    def test_exact_weighted_statistics_and_missing(self):
        counts = Counter({'1':1,'2':1,'3':1,'4':1,'':1,'  ':1,'NaN':1})
        p = column_profile('Distance', counts, 7)
        self.assertEqual(p['vacios'],1)
        self.assertEqual(p['solo_espacios'],1)
        self.assertEqual(p['marcadores_textuales_ausencia'],1)
        self.assertEqual(p['numericos_finitos'],4)
        self.assertEqual(p['media'],2.5)
        self.assertEqual(p['q1'],1.75)
        self.assertEqual(p['q3'],3.25)
        self.assertEqual(quantile(Counter({3:4}),.5),3)
        self.assertEqual(column_profile('OriginAirportID',Counter({'0001':2}),2)['media'],'')

    def test_negative_duration_is_flagged_but_negative_delay_is_valid(self):
        checks=Checks()
        numeric_checks('CRSElapsedTime',Counter({'-56.00':1,'60.00':2}),checks)
        numeric_checks('ArrDelay',Counter({'-10.00':3}),checks)
        self.assertEqual(checks.stats[('Q14','CRSElapsedTime')][:2],[3,1])
        self.assertNotIn(('Q14','ArrDelay'),checks.stats)

    def test_complete_run_preserves_sources_and_distinguishes_duplicates(self):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            source=root/'data'
            source.mkdir()
            fields=list(SPANISH)
            self.assertEqual(len(fields),109)
            (source/'readme.html').write_text('<table>'+''.join(
                f'<tr><td>{f}</td><td>Definición {f}</td></tr>' for f in fields)+'</table>')
            base={f:('0000' if f in HOURS else 'X' if f in TEXT else '0' if f in FLAGS else '1') for f in fields}
            base.update(FlightDate='2011-12-01', Year='2011', Quarter='4', Month='12',
                        DayofMonth='1', DayOfWeek='4', CRSDepTime='0900',
                        OriginCityName='Ciudad, región', DepDelay='-6', DepDelayMinutes='0',
                        DepDel15='0', ArrDelay='32', ArrDelayMinutes='32', ArrDel15='1',
                        Cancelled='0',Diverted='0',CancellationCode='')
            altered=dict(base,ArrDelay='0',ArrDelayMinutes='0',ArrDel15='0')
            cancelled=dict(base,Flight_Number_Reporting_Airline='2',Cancelled='1',
                           ArrDelay='',ActualElapsedTime='',ArrDelayMinutes='',ArrDel15='',
                           CRSElapsedTime='-56.00',CRSDepTime='')
            diverted=dict(base,Flight_Number_Reporting_Airline='3',Diverted='1',
                          ArrDelay='',ActualElapsedTime='',ArrDelayMinutes='',ArrDel15='',
                          DivActualElapsedTime='-95.00')
            path=source/'vuelos_2011_12.csv'
            with path.open('w',newline='') as f:
                w=csv.writer(f)
                w.writerow(fields+[''])
                for row in (base,base,altered,cancelled,diverted):
                    w.writerow([row[n] for n in fields]+[''])
                w.writerow(['registro','con','estructura','incorrecta'])
            original=sha_file(path)
            with contextlib.redirect_stdout(io.StringIO()):
                summary=main(['--data-dir',str(source),'--output-dir',str(root/'resultados')])
            self.assertEqual(sha_file(path),original)
            self.assertEqual(summary['filas'],6)
            self.assertEqual(summary['filas_estructura_valida'],5)
            self.assertEqual(summary['filas_estructura_invalida'],1)
            self.assertEqual(summary['campos_documentados'],109)
            self.assertEqual(summary['periodos_esperados'],132)
            self.assertEqual(summary['periodos_observados'],1)
            self.assertEqual(summary['duplicados']['grupos_duplicados_exactos'],1)
            self.assertEqual(summary['duplicados']['duplicados_exactos_excedentes'],1)
            self.assertEqual(summary['duplicados']['registros_en_clave_repetida'],3)
            self.assertEqual(summary['controles']['Q08']['incumplimientos'],0)
            self.assertEqual(summary['controles']['Q09']['incumplimientos'],1)
            self.assertEqual(summary['controles']['Q06']['incumplimientos'],0)
            self.assertEqual(summary['controles']['Q14']['incumplimientos'],2)
            self.assertEqual(summary['controles']['Q10']['incumplimientos'],1)
            with gzip.open(root/'resultados'/'linaje_registros.csv.gz','rt') as f:
                self.assertEqual(len(list(csv.DictReader(f))),6)
            with (root/'resultados'/'cobertura_mensual.csv').open() as f:
                self.assertEqual(len(list(csv.DictReader(f))),132)
            self.assertFalse(list(root.glob('indice_diagnostico_*')))
            with contextlib.redirect_stdout(io.StringIO()):
                make_documents(root/'resultados',root/'documentos')
                locate(root/'resultados',root/'documentos')
            evidence=verify(root/'resultados',root/'documentos')
            self.assertEqual(evidence['estado'],'verificada')
            self.assertTrue(evidence['linaje_completo'])
            with (root/'resultados'/'incidencias_medidas_negativas.csv').open() as f:
                located=list(csv.DictReader(f))
            self.assertEqual({r['valor_original'] for r in located},{'-56.00','-95.00'})
            self.assertEqual(len(located),2)
            # La ejecución concurrente debe conservar el resultado y el orden
            # incluso con duplicados presentes en dos archivos diferentes.
            second=source/'vuelos_otro_2011_12.csv'
            second.write_bytes(path.read_bytes())
            with contextlib.redirect_stdout(io.StringIO()):
                sequential=main(['--data-dir',str(source),'--output-dir',str(root/'secuencial')])
            subprocess.run([sys.executable,'-B',str(Path(__file__).resolve().parents[1]/'scripts'/'diagnostico_paralelo.py'),
                '--data-dir',str(source),'--output-dir',str(root/'paralelo'),'--workers','2'],
                check=True,capture_output=True,text=True)
            import json
            parallel=json.loads((root/'paralelo'/'resumen.json').read_text())
            for field in ('archivos','filas','filas_estructura_valida','filas_estructura_invalida',
                          'duplicados','estados','controles','periodos_observados'):
                self.assertEqual(parallel[field],sequential[field],field)
            with gzip.open(root/'secuencial'/'linaje_registros.csv.gz','rt') as a, gzip.open(root/'paralelo'/'linaje_registros.csv.gz','rt') as b:
                self.assertEqual(a.read(),b.read())
            with contextlib.redirect_stdout(io.StringIO()):
                comparison=update(root/'resultados',root/'paralelo',root/'documentos_ampliados',2)
            self.assertEqual(comparison['archivos_comunes'],1)
            self.assertTrue(comparison['archivos_comunes_sin_cambios'])
            self.assertEqual(comparison['registros_agregados'],6)
            self.assertEqual(comparison['archivos_agregados'],1)
            self.assertTrue(comparison['controles_con_cambio_incumplimientos'])
            with contextlib.redirect_stdout(io.StringIO()):
                incomplete=detail(root/'paralelo',root/'documentos_ampliados')
            self.assertEqual(len(incomplete),2)
            self.assertTrue(all(json.loads(r['campos_ausentes'])==['CRSDepTime'] for r in incomplete))
            self.assertEqual(verify(root/'paralelo',root/'documentos_ampliados')['estado'],'verificada')
            self.assertTrue(validate(root/'resultados',root/'paralelo',root/'documentos_ampliados')['integridad_comparacion'])
            report=root/'documentos'/'04_informe_calidad.md'
            self.assertIn('**1 grupos', report.read_text())
            report.write_text(report.read_text()+'\nCambio sin actualizar la versión.\n')
            with self.assertRaisesRegex(ValueError,'Documento ausente o modificado'):
                verify(root/'resultados',root/'documentos')


if __name__ == '__main__':
    unittest.main()
