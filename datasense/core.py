"""Cálculos deterministas. Los CSV son datos, nunca instrucciones ni archivos ejecutables."""
import csv
import io
import math
from datetime import date
from statistics import mean
from hashlib import sha256

FIELDS = ('fecha', 'registros_procesados', 'tiempo_segundos', 'errores')
MAX_BYTES = 25 * 1024 * 1024
MAX_ROWS = 100_000  # límite académico, no es un benchmark de big data

class ValidationError(ValueError):
    pass


def inspect_csv(content: bytes) -> tuple[dict, list[dict]]:
    if not content or len(content) > MAX_BYTES:
        raise ValidationError('Archivo vacío o superior a 25 MB.')
    try:
        text = content.decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(text, newline=''), strict=True)
        if reader.fieldnames is None or set(reader.fieldnames) != set(FIELDS) or len(reader.fieldnames) != len(FIELDS):
            raise ValidationError('Encabezados requeridos: ' + ', '.join(FIELDS))
        seen, valid = set(), []
        total = duplicates = missing = invalid = 0
        for row in reader:
            total += 1
            if total > MAX_ROWS:
                raise ValidationError('Límite de 100 000 filas superado.')
            if None in row:
                invalid += 1
                continue
            key = tuple(row.get(f) for f in FIELDS)
            if key in seen:
                duplicates += 1
                continue
            seen.add(key)
            if any(v is None or not v.strip() for v in key):
                missing += 1
                continue
            try:
                day = date.fromisoformat(row['fecha']).isoformat()
                n = int(row['registros_procesados'])
                seconds = float(row['tiempo_segundos'])
                errors = int(row['errores'])
                if n < 0 or errors < 0 or errors > n or not math.isfinite(seconds) or seconds < 0:
                    raise ValueError('Rango inválido')
            except (ValueError, OverflowError):
                invalid += 1
                continue
            valid.append(dict(fecha=day, registros_procesados=n, tiempo_segundos=seconds, errores=errors))
        if not total:
            raise ValidationError('El CSV no contiene datos.')
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValidationError('CSV inválido o codificación distinta de UTF-8.') from exc
    quality = dict(filas_originales=total, duplicados_exactos=duplicates, filas_incompletas=missing,
                   filas_invalidas=invalid, filas_validas=len(valid))
    # Cada exclusión es disjunta: duplicado > faltante > inválido.
    assert total == duplicates + missing + invalid + len(valid)
    return quality, valid


def analyze(rows: list[dict]) -> dict:
    if not rows:
        raise ValidationError('Veto de calidad: no existen filas válidas.')
    rows = sorted(rows, key=lambda r: r['fecha'])
    times = [r['tiempo_segundos'] for r in rows]
    # Variación descriptiva entre observaciones cronológicas; no causalidad.
    change = round((times[-1] - times[0]) / times[0] * 100, 2) if len(times) > 1 and times[0] else None
    return dict(filas_analizadas=len(rows), tiempo_promedio=round(mean(times), 2),
                cambio_tiempo_pct=change, registros_promedio=round(mean(r['registros_procesados'] for r in rows),2),
                errores_promedio=round(mean(r['errores'] for r in rows),2),
                serie=[dict(fecha=r['fecha'], tiempo_segundos=r['tiempo_segundos']) for r in rows])


def choose_action(analysis: dict) -> str:
    change = analysis['cambio_tiempo_pct']
    if change is None:
        return 'datos_insuficientes'
    return 'investigar' if change > 10 else 'monitorear'

ACTIONS = {
    'investigar': 'Investigar el incremento del tiempo: comparar carga de trabajo y recursos por periodo antes de optimizar consultas o infraestructura.',
    'monitorear': 'Mantener monitoreo y revisar los indicadores cuando se incorporen nuevos registros.',
    'datos_insuficientes': 'Recolectar observaciones cronológicas comparables antes de evaluar una variación.'
}


def run(content: bytes, mode: str, emit):
    """Emite eventos de ejecución; nunca altera el archivo fuente ni ejecuta recomendaciones."""
    source_hash = sha256(content).hexdigest()
    emit('Inspector', 'inicio', 'Validación de esquema, duplicados, faltantes y tipos.')
    quality, rows = inspect_csv(content)
    emit('Inspector', 'validado', f"{quality['filas_originales']} recibidas; {quality['filas_validas']} válidas. Exclusiones en memoria.")
    if not rows:
        emit('Guardrail', 'veto', 'Sin filas válidas: se bloquea el análisis y la aprobación.')
        return dict(quality=quality, analysis=None, recommendation=None, veto=True, sha256=source_hash)
    if mode == 'crewai':
        from .crew import execute_crew
        analysis, action = execute_crew(quality, rows, emit)
    elif mode == 'demo':
        emit('Analista', 'inicio', 'Recibe diagnóstico; calcula sobre la vista válida.')
        analysis = analyze(rows)
        emit('Analista', 'completado', f"Media {analysis['tiempo_promedio']} s; {analysis['filas_analizadas']} filas.")
        action = choose_action(analysis)
        emit('Asesor', 'completado', 'Recibe diagnóstico y métricas; selecciona una recomendación bajo reglas locales (sin LLM).')
    else:
        raise ValidationError('Modo desconocido.')
    emit('Guardrail', 'validado', 'Salida limitada a acciones de revisión. No se modifica la fuente.')
    return dict(quality=quality, analysis=analysis, recommendation=ACTIONS[action], action=action, veto=False,
                sha256=source_hash, limite='Estadística descriptiva; no implica causalidad. Requiere revisión humana.')
