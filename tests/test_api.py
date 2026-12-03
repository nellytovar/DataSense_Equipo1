import os
import tempfile
import unittest
from pathlib import Path
# Una base aislada; nunca se sobrescriben datos del usuario.
TEMP=tempfile.TemporaryDirectory()
os.environ['DATASENSE_DB']=str(Path(TEMP.name)/'test.sqlite3')
from fastapi.testclient import TestClient
from datasense.api import app
ROOT=Path(__file__).resolve().parents[1]

class ApiTests(unittest.TestCase):
    def setUp(self): self.c=TestClient(app)
    def create(self,name):
        p=ROOT/'data'/name
        r=self.c.post('/runs',files={'file':(p.name,p.read_bytes(),'text/csv')},data={'mode':'demo'})
        self.assertEqual(r.status_code,202)
        return r.json()['id']
    def test_approval_and_repeat_blocked(self):
        rid=self.create('datos_demo.csv'); r=self.c.get('/runs/'+rid).json()
        self.assertEqual(r['status'],'revision'); self.assertEqual(r['result']['analysis']['tiempo_promedio'],49.7)
        self.assertEqual(self.c.post('/runs/'+rid+'/review',json={'decision':'aprobar'}).status_code,200)
        self.assertEqual(self.c.get('/runs/'+rid).json()['review']['decision'],'aprobar')
        self.assertEqual(self.c.post('/runs/'+rid+'/review',json={'decision':'aprobar'}).status_code,409)
    def test_adjustment_note_required(self):
        rid=self.create('datos_demo.csv')
        self.assertEqual(self.c.post('/runs/'+rid+'/review',json={'decision':'ajustar'}).status_code,400)
        self.assertEqual(self.c.post('/runs/'+rid+'/review',json={'decision':'ajustar','nota':'Comparar carga'}).status_code,200)
    def test_veto_cannot_approve(self):
        rid=self.create('datos_veto.csv')
        self.assertEqual(self.c.get('/runs/'+rid).json()['status'],'bloqueado')
        self.assertEqual(self.c.post('/runs/'+rid+'/review',json={'decision':'aprobar'}).status_code,409)
    def test_wrong_file(self):
        r=self.c.post('/runs',files={'file':('x.txt',b'x','text/plain')})
        self.assertEqual(r.status_code,400)
if __name__=='__main__': unittest.main()
