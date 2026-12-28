# Modelo de datos y reglas

[← README](../README.md) · [Flujo de asistencia](flujo-asistencia.md) · [Requisitos](requisitos.md)

El esquema se define en `backend/aplicacion/models.py` y evoluciona mediante las migraciones de `backend/migraciones/versiones/`. Las migraciones son la referencia técnica del esquema vigente.

| Área | Entidades principales | Relación |
| --- | --- | --- |
| Organización | Sede, rol, persona, usuario | Cada persona pertenece a una sede y un rol; puede tener una cuenta. |
| Planificación | Horario, tramo, asignación, tolerancia | Un horario define días y horas; la asignación vincula a una persona durante una vigencia. |
| Asistencia | Punto, puesto abierto, marcado, evento | El marcado identifica persona, punto, tipo, modalidad y hora. |
| Seguimiento | Justificación, reglas de sede, día no lectivo | Permiten interpretar incidencias sin modificar el marcado original. |
| Seguridad | Sesión, evento de seguridad | Registran accesos y acciones auditables. |

## Reglas de la base de datos

- Son únicos los códigos de sede, rol y persona, los documentos informados y los nombres de usuario.
- Una cuenta se vincula como máximo a una persona; las relaciones usan claves foráneas.
- Cada tramo horario tiene un día válido y una salida posterior a la entrada cuando se configura salida.
- Las vigencias de asignaciones y tolerancias son válidas; los minutos de tolerancia no son negativos.
- Los marcados admiten entrada o salida y las modalidades cámara de puesto, escaneo móvil o manual.
- Cada marcado tiene un identificador de evento único; el manual exige motivo y usuario responsable.
- Las justificaciones admiten los tipos y estados definidos por el esquema.

La API aplica reglas adicionales: permisos, secuencia de marcados, vigencia del QR y cálculo de asistencia. La baja de una persona es lógica: desactiva persona y cuenta, revoca sesiones y conserva marcados y justificaciones. Retirar un horario conserva las asignaciones históricas.
