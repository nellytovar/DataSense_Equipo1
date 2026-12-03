"""Dashboard académico. El usuario selecciona el modo explícitamente; sin fallback silencioso."""
import json
import os
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
API=os.getenv('DATASENSE_API_URL','http://127.0.0.1:8000')
DEMO=Path(__file__).parent/'data'/'datos_demo.csv'
st.set_page_config(page_title='DataSense | Equipo 1',page_icon='D',layout='wide')
st.title('DataSense | Centro de análisis')
st.caption('Anáhuac Puebla · Equipo 1 · Prototipo académico B2B · Supervisión humana')
with st.sidebar:
    st.header('01 · Nueva corrida')
    mode=st.radio('Motor', ['crewai','demo'],format_func=lambda m:'CrewAI + LLM (en vivo)' if m=='crewai' else 'Demo determinista (sin LLM)')
    choice=st.radio('Fuente',['Datos de demostración','Cargar CSV'])
    upload=st.file_uploader('Archivo UTF-8, máximo 25 MB',type=['csv']) if choice=='Cargar CSV' else None
    consent=st.checkbox('Confirmo uso de datos sintéticos/autorizados. En CrewAI, las métricas agregadas se envían al proveedor.')
    st.caption('Objetivo fijo: calidad y eficiencia del procesamiento. La fuente no se modifica.')
    if st.button('Validar e iniciar',disabled=not consent or (choice=='Cargar CSV' and upload is None),type='primary'):
        try:
            name,content=(DEMO.name,DEMO.read_bytes()) if choice=='Datos de demostración' else (upload.name,upload.getvalue())
            resp=requests.post(API+'/runs',files={'file':(name,content,'text/csv')},data={'mode':mode},timeout=15)
            resp.raise_for_status(); st.session_state['rid']=resp.json()['id']
        except requests.RequestException as exc: st.error(f'No se pudo iniciar: {exc}')

@st.fragment(run_every=1.0)
def monitor():
    rid=st.session_state.get('rid')
    if not rid:
        st.info('Selecciona una fuente e inicia una corrida en el menú lateral.'); return
    try:
        r=requests.get(API+'/runs/'+rid,timeout=5); r.raise_for_status(); state=r.json()
    except requests.RequestException as exc:
        st.error(f'API no disponible: {exc}'); return
    st.subheader('02 · Supervisión de ejecución')
    st.write(f"Corrida {rid[:8]} · {state['archivo']} · modo **{state['mode']}** · estado **{state['status']}**")
    events=state['events']; done={e['agente'] for e in events if e['evento']=='completado' and e['agente'] in {'Inspector','Analista','Asesor'}}
    if state['mode']=='demo' and any(e['agente']=='Inspector' and e['evento']=='validado' for e in events): done.add('Inspector')
    st.progress(len(done)/3,text=f'{len(done)}/3 etapas completadas')
    if events: st.dataframe(pd.DataFrame(events)[['hora','agente','evento','resumen']],hide_index=True,use_container_width=True)
    result=state.get('result')
    if state['status'] in ['bloqueado','error']:
        st.error(state.get('error') or 'VETO DE CALIDAD: sin filas válidas. Aprobación deshabilitada.')
    if result:
        st.subheader('03 · Resultados auditables')
        q=result['quality']; cols=st.columns(4)
        for c,k,label in zip(cols,['filas_originales','filas_validas','duplicados_exactos','filas_incompletas'],['Recibidas','Válidas','Duplicados','Incompletas']): c.metric(label,q[k])
        st.caption(f"Filas inválidas: {q['filas_invalidas']} · Exclusiones disjuntas · SHA-256 fuente: {result['sha256']}")
        if q['filas_originales']!=q['filas_validas']: st.warning('Alerta de calidad: revisar exclusiones antes de utilizar la recomendación.')
        a=result.get('analysis')
        if a:
            c1,c2=st.columns(2); c1.metric('Tiempo medio',f"{a['tiempo_promedio']:.2f} s"); c2.metric('Variación primera-última',f"{a['cambio_tiempo_pct']}%" if a['cambio_tiempo_pct'] is not None else 'N/D')
            st.line_chart(pd.DataFrame(a['serie']),x='fecha',y='tiempo_segundos')
            st.write('**Recomendación:** '+result['recommendation']); st.caption(result['limite'])
            st.caption(f"Tiempo de ejecución de la corrida: {state.get('elapsed_seconds')} s (no es el tiempo medio de los registros).")
        st.subheader('04 · Control humano')
        if state['status']=='revision':
            with st.form('review_'+rid):
                decision=st.radio('Decisión',['aprobar','rechazar','ajustar'],horizontal=True)
                note=st.text_area('Nota (obligatoria al ajustar)',max_chars=1000)
                if st.form_submit_button('Registrar revisión'):
                    try:
                        rr=requests.post(API+'/runs/'+rid+'/review',json={'decision':decision,'nota':note},timeout=5)
                        rr.raise_for_status(); st.rerun()
                    except requests.RequestException as exc: st.error(f'Revisión no registrada: {exc}')
        elif state.get('review'): st.success('Revisión registrada: '+state['review']['decision']); st.write(state['review']['nota'])
        else: st.caption('Aprobación no disponible.')
        st.download_button('Descargar evidencia JSON',json.dumps(state,ensure_ascii=False,indent=2),'corrida_'+rid[:8]+'.json','application/json')
    st.caption('Los eventos son traspasos, herramientas y resultados verificables, no razonamiento privado. Aprobar no ejecuta cambios externos.')
monitor()
