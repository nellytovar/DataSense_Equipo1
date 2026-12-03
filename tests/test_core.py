import unittest
from pathlib import Path
from hashlib import sha256
from datasense.core import run, inspect_csv, analyze, ValidationError
ROOT=Path(__file__).resolve().parents[1]
class CoreTests(unittest.TestCase):
    def test_demo(self):
        path=ROOT/'data'/'datos_demo.csv'; content=path.read_bytes(); events=[]
        r=run(content,'demo',lambda *x:events.append(x))
        self.assertEqual(r['quality'],dict(filas_originales=12,duplicados_exactos=1,filas_incompletas=1,filas_invalidas=0,filas_validas=10))
        self.assertEqual(r['analysis']['tiempo_promedio'],49.7)
        self.assertEqual(r['analysis']['cambio_tiempo_pct'],40.48)
        self.assertEqual(r['action'],'investigar')
        self.assertEqual(r['sha256'],sha256(path.read_bytes()).hexdigest())
        self.assertEqual(content,path.read_bytes())
        self.assertFalse(r['veto']); self.assertTrue(events)
    def test_veto(self):
        r=run((ROOT/'data'/'datos_veto.csv').read_bytes(),'demo',lambda *x:None)
        self.assertTrue(r['veto']); self.assertIsNone(r['recommendation'])
    def test_wrong_header(self):
        with self.assertRaises(ValidationError): inspect_csv(b'x,y\n1,2\n')
    def test_nonfinite(self):
        q,rows=inspect_csv(b'fecha,registros_procesados,tiempo_segundos,errores\n2026-09-01,1,nan,0\n')
        self.assertEqual(q['filas_invalidas'],1); self.assertEqual(rows,[])
    def test_zero_baseline(self):
        _,rows=inspect_csv(b'fecha,registros_procesados,tiempo_segundos,errores\n2026-09-01,1,0,0\n2026-09-02,2,2,0\n')
        self.assertIsNone(analyze(rows)['cambio_tiempo_pct'])
if __name__=='__main__':unittest.main()
