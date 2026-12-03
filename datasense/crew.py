"""CrewAI: tres agentes, herramientas de alcance fijo, contexto secuencial y validación posterior."""
import json
import os
from typing import Literal, Type
from pydantic import BaseModel, ConfigDict
from .core import analyze, choose_action

class EmptyInput(BaseModel):
    """La herramienta solo puede acceder a la vista autorizada de esta corrida."""
    model_config = ConfigDict(extra='forbid')

class QualityOutput(BaseModel):
    filas_originales: int
    duplicados_exactos: int
    filas_incompletas: int
    filas_invalidas: int
    filas_validas: int

class AnalysisOutput(BaseModel):
    filas_analizadas: int
    tiempo_promedio: float
    cambio_tiempo_pct: float | None
    registros_promedio: float
    errores_promedio: float

class AdviceOutput(BaseModel):
    accion: Literal['investigar', 'monitorear', 'datos_insuficientes']


def execute_crew(quality, rows, emit):
    from crewai import Agent, Task, Crew, Process, LLM
    from crewai.tools import BaseTool
    model = os.getenv('CREWAI_MODEL', '').strip()
    if not model:
        raise RuntimeError('Configurar CREWAI_MODEL en .env con un modelo disponible.')
    kwargs = {'model':model, 'temperature':0, 'timeout':45}
    if os.getenv('CREWAI_BASE_URL'):
        kwargs['base_url'] = os.environ['CREWAI_BASE_URL']
    llm = LLM(**kwargs)
    calls = {'quality':0,'analysis':0}
    calculated = analyze(rows)
    metrics = {k:v for k,v in calculated.items() if k != 'serie'}

    class QualityTool(BaseTool):
        name: str = 'Auditor de calidad CSV'
        description: str = 'Devuelve los conteos verificados del CSV autorizado, sin argumentos.'
        args_schema: Type[BaseModel] = EmptyInput
        def _run(self) -> str:
            calls['quality'] += 1
            emit('Inspector', 'tool', 'Auditor de calidad consultado por CrewAI.')
            return json.dumps(quality, ensure_ascii=False)

    class AnalysisTool(BaseTool):
        name: str = 'Analizador descriptivo CSV'
        description: str = 'Devuelve métricas de las filas completas y únicas, sin argumentos.'
        args_schema: Type[BaseModel] = EmptyInput
        def _run(self) -> str:
            calls['analysis'] += 1
            emit('Analista', 'tool', 'Herramienta estadística consultada por CrewAI.')
            return json.dumps(metrics, ensure_ascii=False)

    def make_guard(expected, schema, role, required_call=None):
        # Guardrail de función, no evaluación por otro LLM.
        def validate(output):
            try:
                obj = output.pydantic or schema.model_validate_json(output.raw)
                actual = obj.model_dump()
                if actual != expected or (required_call and not calls[required_call]):
                    if role == 'Asesor':
                        emit(role, 'guardrail', f'Accion recibida: {actual.get("accion")}; accion esperada: {expected["accion"]}.')
                        return False, ('Revisa cambio_tiempo_pct del contexto del Analista. '
                                       'Si es null, usa datos_insuficientes; si es mayor que 10, '
                                       'usa investigar; en cualquier otro caso, usa monitorear. '
                                       'Devuelve solamente un objeto JSON con el campo accion.')
                    return False, 'Usa la herramienta asignada y reproduce exactamente la salida verificada.'
                return True, output.raw
            except Exception:
                return False, 'Devuelve exclusivamente la estructura solicitada.'
        return validate

    def callback(role):
        def done(output):
            emit(role, 'completado', 'Task terminada; salida validada y disponible como contexto.')
        return done

    common = dict(llm=llm, allow_delegation=False, verbose=False, max_iter=4)
    inspector = Agent(role='Especialista en calidad e ingestión de datos', goal='Verificar conteos y exclusiones',
        backstory='Ingeniera de datos rigurosa; solo lectura, sin inferencias.', tools=[QualityTool()], **common)
    analyst = Agent(role='Analista exploratorio de datos', goal='Obtener métricas reproducibles',
        backstory='Estadístico descriptivo; distingue tendencia de causalidad.', tools=[AnalysisTool()], **common)
    advisor = Agent(role='Asesor para decisiones', goal='Seleccionar una revisión supervisable',
        backstory='Asesor prudente; jamás ejecuta acciones externas.', tools=[], **common)
    q = Task(description='Llama al Auditor de calidad CSV. Devuelve sus cinco conteos exactamente.',
        expected_output='JSON con filas_originales, duplicados_exactos, filas_incompletas, filas_invalidas y filas_validas.',
        agent=inspector, output_pydantic=QualityOutput, guardrail=make_guard(quality,QualityOutput,'Inspector','quality'),
        guardrail_max_retries=1, callback=callback('Inspector'))
    a = Task(description='Usa diagnóstico previo y llama al Analizador descriptivo CSV. Devuelve exactamente sus cinco métricas.',
        expected_output='JSON con filas_analizadas, tiempo_promedio, cambio_tiempo_pct, registros_promedio y errores_promedio.',
        agent=analyst, context=[q], output_pydantic=AnalysisOutput,
        guardrail=make_guard(metrics,AnalysisOutput,'Analista','analysis'), guardrail_max_retries=1, callback=callback('Analista'))
    expected_action = {'accion':choose_action(calculated)}
    d = Task(description=(
        'Lee los resultados validados del Inspector y del Analista. '
        'Para seleccionar la accion, usa exclusivamente el campo cambio_tiempo_pct del Analista. '
        'Este campo ya esta expresado en puntos porcentuales: 15 significa 15%, no 0.15%. '
        'Aplica las reglas en orden: (1) si es null, accion datos_insuficientes; '
        '(2) si el valor numerico es estrictamente mayor que 10, accion investigar; '
        '(3) si el valor numerico es menor o igual que 10, accion monitorear. '
        'No recalcules las metricas, no apliques valor absoluto y no uses herramientas. '
        'Devuelve exclusivamente un objeto JSON con una sola clave accion y uno de los tres valores permitidos. '
        'No agregues explicaciones, otros campos ni Markdown. No ejecutes acciones externas.'),
        expected_output='Un objeto JSON con la clave accion y un valor literal permitido: investigar, monitorear o datos_insuficientes.',
        agent=advisor, context=[q,a], output_pydantic=AdviceOutput,
        guardrail=make_guard(expected_action,AdviceOutput,'Asesor'), guardrail_max_retries=2,
        callback=callback('Asesor'))
    emit('CrewAI','inicio','Process.sequential: Inspector → Analista → Asesor; delegación deshabilitada.')
    result = Crew(agents=[inspector,analyst,advisor],tasks=[q,a,d],process=Process.sequential,verbose=False).kickoff()
    # Segunda verificación fuera del framework: fallo cerrado si el LLM inventa datos.
    for task, schema, expected in ((q,QualityOutput,quality),(a,AnalysisOutput,metrics),(d,AdviceOutput,expected_action)):
        obj = task.output.pydantic or schema.model_validate_json(task.output.raw)
        if obj.model_dump() != expected:
            raise RuntimeError('Veto: salida del agente no coincide con evidencia determinista.')
    if not all(calls.values()):
        raise RuntimeError('Veto: no se verificó uso de las herramientas.')
    return calculated, expected_action['accion']
