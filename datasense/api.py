"""API local: trabajos en segundo plano y consulta REST; SQLite conserva resultados y revisión."""
import json
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from uuid import uuid4
from contextlib import closing
from dotenv import load_dotenv
from fastapi import FastAPI, BackgroundTasks, File, Form, UploadFile, HTTPException
from pydantic import BaseModel, Field
from .core import run, MAX_BYTES, ValidationError

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.getenv('DATASENSE_DB', str(ROOT/'runtime'/'runs.sqlite3')))
DB.parent.mkdir(parents=True, exist_ok=True)

def connect():
    return sqlite3.connect(DB, timeout=10)
with closing(connect()) as c, c:
    c.execute('CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, data TEXT NOT NULL)')

app = FastAPI(title='DataSense API', version='0.1.0')

def update(rid, fn):
    with closing(connect()) as c, c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute('SELECT data FROM runs WHERE id=?',(rid,)).fetchone()
        if not row: raise HTTPException(404,'Corrida no encontrada')
        data=json.loads(row[0]); fn(data)
        c.execute('UPDATE runs SET data=? WHERE id=?',(json.dumps(data,ensure_ascii=False),rid))
        return data

def work(rid, content, mode):
    start=time.perf_counter()
    def emit(agent, event, summary):
        entry=dict(hora=datetime.now(timezone.utc).isoformat(),agente=agent,evento=event,resumen=summary)
        update(rid,lambda r:r['events'].append(entry))
        print(f'{rid[:8]} | {agent} | {event} | {summary}',flush=True)
    try:
        result=run(content,mode,emit)
        update(rid,lambda r:r.update(result=result,status='bloqueado' if result['veto'] else 'revision',elapsed_seconds=round(time.perf_counter()-start,3)))
    except ValidationError as exc:
        emit('Guardrail','veto',str(exc)); update(rid,lambda r:r.update(status='bloqueado',error=str(exc)))
    except Exception as exc:
        # Evitar exponer credenciales, contenido de proveedores o trazas privadas.
        message='Error de ejecución. Compruebe configuración del proveedor y dependencias.'
        emit('Guardrail','error',f'{type(exc).__name__}: {message}'); update(rid,lambda r:r.update(status='error',error=message))

@app.get('/health')
def health(): return {'ok':True}

@app.post('/runs',status_code=202)
async def create_run(background_tasks:BackgroundTasks,file:UploadFile=File(...),mode:Literal['demo','crewai']=Form('demo')):
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(400,'Seleccione un CSV.')
    content=await file.read(MAX_BYTES+1); await file.close()
    if not content or len(content)>MAX_BYTES: raise HTTPException(400,'Archivo vacío o mayor a 25 MB.')
    rid=str(uuid4()); state=dict(id=rid,archivo=Path(file.filename).name,mode=mode,status='procesando',events=[],result=None,review=None)
    with closing(connect()) as c,c: c.execute('INSERT INTO runs VALUES (?,?)',(rid,json.dumps(state,ensure_ascii=False)))
    background_tasks.add_task(work,rid,content,mode)
    return {'id':rid,'status':'procesando'}

@app.get('/runs/{rid}')
def get_run(rid:str):
    with closing(connect()) as c: row=c.execute('SELECT data FROM runs WHERE id=?',(rid,)).fetchone()
    if not row: raise HTTPException(404,'Corrida no encontrada')
    return json.loads(row[0])

class Review(BaseModel):
    decision:Literal['aprobar','rechazar','ajustar']
    nota:str=Field(default='',max_length=1000)

@app.post('/runs/{rid}/review')
def review(rid:str,review:Review):
    def apply(r):
        if r['status']!='revision' or not r['result'] or r['result']['veto']:
            raise HTTPException(409,'Veto: solo se puede revisar una corrida válida y pendiente.')
        if review.decision=='ajustar' and not review.nota.strip():
            raise HTTPException(400,'Escriba el ajuste solicitado.')
        r.update(status='revisado',review=dict(decision=review.decision,nota=review.nota,hora=datetime.now(timezone.utc).isoformat()))
        r['events'].append(dict(hora=r['review']['hora'],agente='Supervisor',evento=review.decision,resumen='Revisión registrada. No ejecuta cambios externos.'))
    return update(rid,apply)
