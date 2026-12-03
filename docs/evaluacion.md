# Evaluación frente a PEAS — evidencia y pendientes

Las metas son las definidas en fase 2. No son resultados alcanzados. Los resultados locales se limitan al CSV reconstruido y las pruebas deterministas de núcleo/API.

| Métrica | Meta fase 2 | Evidencia disponible / resultado | Método pendiente |
|---|---|---|---|
| Eficiencia | Reducción ≥20% | No evaluada; 49.70 s es promedio de la variable, no runtime del sistema | 5+ repeticiones baseline vs MAS con mismo dataset, máquina y salida; (mediana baseline − mediana MAS)/mediana baseline ×100 |
| Calidad datos | ≥55% problemas detectados | 2/2 problemas introducidos detectados en caso normal (100% de ese caso únicamente) | Múltiples CSV etiquetados; detecciones correctas/problemas reales; medir falsos positivos |
| Calidad análisis | ≥50% resultados validados | 3/3 verificaciones de caso normal: filas válidas, media y variación (100% de esas 3 comprobaciones) | Contrastar más métricas y casos con cálculo independiente |
| Relevancia | ≥80% valoración positiva | No evaluada | Encuesta a usuarios; positivas/total |
| Autonomía | ≥80% tareas completadas sin intervención | Demo Python completa 3 etapas; no demuestra autonomía MAS | Tareas CrewAI completadas sin intervención (excluir revisión humana obligatoria)/tareas programadas |
| Adaptabilidad | ≥85% selección adecuada | Veto y cambio no disponible cubiertos por pruebas; no se acredita meta | Casos limpios, incompletos, sin datos, fechas desordenadas, tendencias múltiples; decisión correcta/casos |
| Recursos | Dentro de límites asignados | Límite archivo 25 MB y 100 000 filas; CPU/RAM no medidos | Definir presupuesto de recursos, medir pico RSS y CPU con misma máquina |
| Apoyo decisiones | ≥80% usuarios consideran útil | No evaluada | Evaluación humana separada de relevancia, con evidencia y criterios |

**Caso normal:** fuente sintética reconstruida; 12 filas, 1 duplicado, 1 faltante, 10 válidas, media 49.70 s, variación +40.48%, 108.2 registros promedio y 0.9 errores promedio. La variación es descriptiva. El archivo original no se modifica. **Caso veto:** 2 filas, 1 faltante, 1 inválida; 0 válidas y aprobación denegada HTTP 409.

Registrar después del ensayo: fecha, versiones Python y paquetes, modelo/proveedor, dataset, tiempo de corrida, resultado de cada Task, uso de herramientas, salida estructurada, aprobación/ajuste, evidencia JSON. Si falla una tarea, registrar fallo y no dar por aprobada. Comparar la evidencia con esta tabla y actualizar lámina 8. Las nueve pruebas locales de núcleo/API no prueban la ejecución CrewAI ni la interfaz Streamlit.
