# Flujo de asistencia

[← README](../README.md) · [Funciones por rol](funcionalidades.md) · [Modelo de datos](modelo-datos.md)

![Diagrama del flujo de asistencia](flujo-asistencia.svg)

## 1. Preparación

El administrador registra personas, horarios y tolerancias. Un operador o administrador abre su puesto y elige las modalidades QR habilitadas. Cada puesto abierto pertenece a su encargado y puede funcionar junto a otros puestos de la sede.

## 2. Marcado con QR

| Modalidad | Acción |
| --- | --- |
| Cámara del puesto | El puesto lee el QR del carnet de la persona. |
| Escaneo móvil | El puesto presenta un QR dinámico y la persona lo escanea desde su móvil autenticado. |

La API valida el QR, el puesto, la cuenta y la secuencia de entrada o salida. Un QR vencido o inválido no produce un marcado. El sistema comprueba el horario y la tolerancia aplicables para comunicar el resultado. Un marcado aceptado guarda fecha, hora, modalidad y persona; el puesto responsable muestra la confirmación.

## 3. Consulta e incidencias

El personal consulta su asistencia. Los encargados consultan el resumen, los marcados de hoy y el diario de su sede. El administrador puede registrar y resolver una justificación. Una entrada manual excepcional identifica el motivo y al usuario responsable.

Los reportes utilizan los marcados y las asignaciones vigentes en el periodo consultado. Los cambios posteriores de horarios no borran marcados históricos.
