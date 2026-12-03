# DataSense | Plan final y guion de exposición

## Prioridad y división del trabajo

| Responsable | Actividades | Entrega verificable | Láminas |
|---|---|---|---|
| Maximiliano | Levantar API, integrar GUI, arquitectura y polling REST; ejecutar prueba en otra máquina | API + diagrama + registro de ensayo | 4 y 7 |
| Ivonne | Caso TI, reglas de control humano; revisar pantallas y validar veto/ajuste | Prueba funcional, texto de guardrails y flujo UX | 2 y 6 |
| Apolinar | Configurar modelo, verificar CrewAI, guardrails, dependencias y publicar GitHub/GitLab | Corrida real con tres Tasks + README + enlace | 5 |
| Nelly | CSV, controles, PEAS, pruebas, evidencias y consolidación de PPT/PDF | Matriz PEAS, resultados comprobados, PDF final | 3 y 8 |
| Todos | Matrículas, NRC, fecha, referencias APA, revisión cruzada, ensayo cronometrado | PDF de 9 diapositivas y enlace activo | 1 y 9 |

## Orden de ejecución

1. Consolidar fuentes: confirmar Equipo 1, nombres, matrículas, NRC, fecha y URL; recuperar HTML original si desean conservarlo.
2. Apolinar prueba `python -m datasense.cli --mode crewai`. No avanzar con afirmaciones de operación real hasta lograr tres Tasks y herramientas verificadas. Fijar dependencias tras ensayo.
3. Maximiliano ejecuta API y Streamlit, verifica `POST /runs`, polling, JSON y registro de revisión. Ivonne verifica alerta/veto, ajuste obligatorio y bloqueo de doble revisión.
4. Nelly contrasta los CSV y corre tests. Recolectar logs y JSON de modo CrewAI. Comparar con PEAS; no inventar mediciones. Guardar `evidence/ensayo_crewai_...json` y bitácora sin secretos.
5. Actualizar presentación: lámina 6 con capturas reales Streamlit del ensayo, lámina 7 con stack efectivo, lámina 8 con resultado del ensayo y métricas realmente medidas. Completar portada, referencias, y exportar `Presentacion_final_1.pdf`.
6. Publicar repositorio en GitHub/GitLab, verificar enlace y permisos desde una cuenta diferente; clonar y correr desde cero. Ensayo de 10 + 5 min. Solo subir PDF y enlace según rúbrica.

## Exposición (9 min 25 s + 35 s colchón)

| Lámina | Tiempo | Quién | Mensaje |
|---|---:|---|---|
| 1 | 0:25 | Ivonne | DataSense, integrantes y contexto |
| 2 | 1:05 | Ivonne | Problema TI; por qué MAS vs monolito |
| 3 | 1:25 | Nelly | PEAS, objetivos y entorno adaptado |
| 4 | 1:15 | Maximiliano | Tres perfiles, herramientas y permisos |
| 5 | 1:25 | Apolinar | Tasks, contexto, salida estructurada y guardrails |
| 6 | 1:05 | Ivonne | Entrada, monitor, resultado, control humano |
| 7 | 1:10 | Maximiliano | Capas, endpoints REST, worker y SQLite |
| 8 | 1:25 | Nelly | Datos verificados, limitaciones y roadmap |
| 9 | 0:15 | Apolinar | Fuentes y transición a demostración |

Guion demo (máximo 5 min): 0:00–0:40 Ivonne: seleccionar CSV sintético y modo CrewAI, dar inicio. 0:40–2:15 Apolinar: enseñar terminal y monitor, contexto y herramientas; no leer pensamiento privado. 2:15–3:15 Nelly: revisar 12/10 filas, dos hallazgos, 49.7 s y +40.48%; interpretar recomendación sin causalidad. 3:15–4:00 Ivonne: registrar ajuste y descargar JSON. 4:00–4:40 Maximiliano: cargar `datos_veto.csv`, demostrar bloqueo de revisión. 4:40–5:00 cierre y límites. Si el modelo excede tiempos, explicar fallo y usar demo determinista como respaldo claramente identificado; ensayar de antemano y llevar evidencia de corrida CrewAI anterior.

## Checklist de rúbrica

- [ ] C1 (20%): 9 láminas exactas, 4 integrantes, 10 min, portada completa.
- [ ] C2 (25%): PEAS → agentes → Tasks → GUI; `role`, `goal`, `backstory`, herramientas, delegación, guardrails; capas y REST.
- [ ] C3 (25%): ejecutar CrewAI real en 5 min, ver transferencia de contexto y herramientas, veto y control humano. **Pendiente prueba con proveedor y GUI.**
- [ ] C4 (20%): README, código, requirements, .env.example, data sintética, reproducción limpia y enlace GitHub/GitLab.
- [ ] C5 (10%): PDF `Presentacion_final_1.pdf` (confirmar equipo), referencias APA-7, enlace activo y entrega a tiempo.

## Publicación

Crear repositorio vacío DataSense_Equipo1. Desde raíz, ejecutar `git init`, `git add .`, `git status` (verificar que no incluye `.env`, runtime ni datos privados), `git commit -m "Integración final DataSense"`, `git branch -M main`, `git remote add origin URL_REAL_DEL_REPOSITORIO`, `git push -u origin main`. Crear un README con enlace solo tras publicar. Si es privado, conceder acceso al profesor y verificarlo. No incluir claves API. No se ha publicado este ZIP en una cuenta externa.
