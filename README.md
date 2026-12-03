# DataSense | Centro de análisis

Proyecto final de Inteligencia Artificial
Universidad Anáhuac Puebla — Equipo 1

## 1. Descripción del proyecto

DataSense es un Sistema Multiagente (MAS) orientado al
análisis de calidad de datos, eficiencia del procesamiento
y apoyo a la toma de decisiones con supervisión humana.

El sistema permite cargar archivos CSV, identificar
problemas de calidad, calcular estadísticas descriptivas
y generar recomendaciones auditables.

## 2. Arquitectura multiagente

El sistema utiliza tres agentes especializados:

- Inspector: identifica duplicados, datos faltantes
  y registros inválidos.
- Analista: calcula indicadores estadísticos y
  analiza el comportamiento de los datos.
- Asesor: genera recomendaciones sujetas a
  reglas de validación y revisión humana.

La orquestación se realiza mediante CrewAI,
utilizando un proceso secuencial.

## 3. Arquitectura tecnológica

- Python 3.12: procesamiento y lógica del sistema.
- CrewAI: orquestación multiagente.
- Ollama: servidor local de inteligencia artificial.
- Qwen 2.5:7b: modelo de lenguaje.
- FastAPI: backend y API REST.
- Pydantic: validación de datos y salidas.
- SQLite: persistencia de corridas y revisiones.
- Streamlit: interfaz gráfica.

Flujo de operación:

Usuario -> Streamlit -> FastAPI
-> CrewAI -> Ollama

FastAPI administra la persistencia mediante SQLite.

## 4. Marco PEAS

| Componente  | Descripción                                                                                     |
| ----------- | ----------------------------------------------------------------------------------------------- |
| Performance | Eficiencia, calidad, autonomía, adaptabilidad, relevancia, recursos y apoyo a decisiones.       |
| Environment | Entorno empresarial B2B de análisis de datos, representado mediante CSV sintéticos.             |
| Actuators   | Recomendaciones, alertas, indicadores, visualizaciones y solicitudes de revisión.               |
| Sensors     | Archivos CSV, métricas de procesamiento, resultados de herramientas y retroalimentación humana. |

## 5. Prerrequisitos

- Python 3.12.
- Ollama instalado y funcionando.
- Modelo Qwen 2.5:7b.
- Memoria y almacenamiento suficientes para el modelo.
- Git o GitHub Desktop para obtener el código.

## 6. Instalación

Abrir una terminal en la carpeta del proyecto.

Descargar el modelo de Ollama:

```bash
ollama pull qwen2.5:7b
```

Crear el ambiente virtual:

```bash
python3.12 -m venv .venv
```

Activar el ambiente virtual en macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Consultar requirements-lock.txt para conocer las
versiones utilizadas durante la validación del proyecto.

Crear el archivo de configuración local:

```bash
cp .env.example .env
```

Mantener Ollama abierto durante la ejecución.

## 7. Pruebas automáticas

```bash
python -m unittest discover -s tests -v
```

## 8. Ejecución desde la terminal

Modo determinista:

```bash
python -m datasense.cli --csv data/datos_demo.csv --mode demo
```

Modo multiagente con inteligencia artificial:

```bash
python -m datasense.cli --csv data/datos_demo.csv --mode crewai
```

## 9. Iniciar FastAPI

En una terminal con el ambiente virtual activado:

```bash
python -m uvicorn datasense.api:app --host 127.0.0.1 --port 8000
```

Verificar el estado del servidor:

http://127.0.0.1:8000/health

Consultar la documentación de la API:

http://127.0.0.1:8000/docs

## 10. Iniciar Streamlit

Abrir una segunda terminal sin cerrar FastAPI.

```bash
source .venv/bin/activate
```

```bash
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Abrir en el navegador:

http://127.0.0.1:8501

## 11. Demostración del sistema

1. Seleccionar CrewAI + LLM (en vivo).
2. Cargar datos_demo.csv.
3. Confirmar el uso de datos autorizados.
4. Presionar Validar e iniciar.
5. Supervisar la ejecución de los tres agentes.
6. Consultar los indicadores y recomendaciones.
7. Registrar una decisión humana.
8. Descargar la evidencia JSON.

Para demostrar la adaptabilidad, cargar
prueba_estable.csv.

Para demostrar el veto de calidad, cargar
datos_veto.csv.

## 12. Resultados de evaluación PEAS

| Indicador            |              Meta |   Resultado | Cumplimiento |
| -------------------- | ----------------: | ----------: | ------------ |
| Eficiencia           |               20% | -100181.82% | No cumple    |
| Calidad de datos     |               55% |        100% | Cumple       |
| Calidad del análisis |               50% |        100% | Cumple       |
| Autonomía            |               80% |      96.67% | Cumple       |
| Adaptabilidad        |               85% |      87.50% | Cumple       |
| Relevancia           |               80% | No evaluado | N/E          |
| Apoyo a decisiones   |               80% | No evaluado | N/E          |
| Recursos             | Límites asignados | No evaluado | N/E          |

Se aprobaron 17 de las 18 pruebas funcionales originales.

Cuatro de los cinco indicadores PEAS evaluados
alcanzaron sus metas.

La mediana de ejecución fue de 0.011 segundos
en modo determinista y 11.031 segundos en modo CrewAI.

La integración del modelo de lenguaje representa
un costo computacional adicional frente al modo
determinista. No se midió el ahorro frente a un
proceso empresarial manual.

La evaluación completa se encuentra en:

docs/Validacion_DataSense_Etapa8_Final.xlsx

## 13. Guardrails y supervisión humana

El sistema valida la calidad de los datos y las
salidas de los agentes.

El usuario puede aprobar, rechazar o solicitar
un ajuste de la recomendación.

El sistema no modifica el archivo de origen ni
ejecuta decisiones empresariales de forma autónoma.

Durante las pruebas, el guardrail bloqueó una
recomendación incorrecta del Asesor.

## 14. Estructura del repositorio

- datasense/: código fuente.
- data/: conjuntos de datos sintéticos.
- docs/: documentación y evaluación.
- evidence/: capturas, resultados JSON y logs.
- tests/: pruebas automáticas.
- app.py: interfaz gráfica.
- requirements.txt: dependencias.
- requirements-lock.txt: versiones instaladas.
- .env.example: configuración de ejemplo.

## 15. Limitaciones y trabajo futuro

- El sistema requiere una estructura definida de CSV.
- El análisis es descriptivo y no establece causalidad.
- Los datos utilizados son sintéticos.
- Las recomendaciones requieren supervisión humana.
- El registro de ajustes no implica reentrenamiento.
- No se realizó una evaluación formal de recursos
  ni encuestas de usuarios.
- Se requiere ampliar la validación a escenarios
  empresariales reales.

## 16. Referencias técnicas

- CrewAI: https://docs.crewai.com/
- Ollama: https://ollama.com/
- Qwen: https://ollama.com/library/qwen2.5
- FastAPI: https://fastapi.tiangolo.com/
- Streamlit: https://docs.streamlit.io/
- Pydantic: https://docs.pydantic.dev/
