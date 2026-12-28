# Funcionalidades de FyM Pass

[← README](../README.md) · [Flujo de asistencia](flujo-asistencia.md) · [Requisitos](requisitos.md)

El rol **docente** o **administrativo** describe a la persona. El permiso **personal**, **operador** o **administrador** define su acceso; la API comprueba cada operación protegida.

## Personal

- Inicia sesión y cambia la contraseña asignada en su primer acceso.
- Muestra su carnet QR y consulta su propia asistencia.
- Marca entrada y salida presentando su carnet al puesto o escaneando el QR del puesto, según la modalidad habilitada.
- Cambia su contraseña y gestiona sus propias sesiones.

## Operador de asistencia

Conserva las funciones personales y además puede:

- Abrir, configurar y pausar su puesto QR. Varios encargados pueden tener puestos abiertos simultáneamente.
- Consultar el resumen, la asistencia diaria, los marcados de hoy y el historial de su sede.
- Registrar manualmente una entrada del día con motivo y responsable.
- Consultar personas, carnets, horarios, expedientes, incidencias y justificaciones existentes.
- Consultar y exportar reportes de asistencia.

El operador no registra ni resuelve justificaciones. Tampoco modifica personas, horarios, reglas, cuentas ajenas o la preplanilla docente.

## Administrador

Además de las funciones del operador, puede:

- Registrar y editar personas, darlas de baja de forma lógica y reactivarlas.
- Crear, editar, asignar y retirar horarios; configurar tolerancias y días no lectivos.
- Registrar y resolver justificaciones de faltas o tardanzas.
- Consultar y exportar la preplanilla docente estimada.
- Restablecer accesos, renovar carnets y revisar la auditoría de seguridad.

La baja desactiva el acceso y el carnet, pero conserva los marcados y justificaciones anteriores. El retiro de un horario conserva su historial.

## Pantallas principales

| Pantalla | Finalidad |
| --- | --- |
| Puesto de asistencia | Configurar el QR y comprobar los marcados del día. |
| Resumen y asistencia diaria | Consultar la jornada de la sede. |
| Registro manual | Registrar una entrada excepcional con motivo. |
| Reportes | Filtrar periodos y exportar asistencia. |
| Justificaciones | Consultar incidencias; el administrador puede registrarlas y resolverlas. |
| Personas, horarios y reglas | Consultar la organización; el administrador puede modificarla. |
| Seguridad de la cuenta | Cambiar la contraseña y gestionar sesiones propias. |
