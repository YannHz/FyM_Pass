# Backend de FyM Pass

[← README](../README.md) · [Frontend](frontend.md) · [Modelo de datos](modelo-datos.md) · [Flujo de asistencia](flujo-asistencia.md)

![Capas y organización del backend](backend-capas.svg)

El backend es una API HTTP desarrollada en Python. Recibe las solicitudes que Caddy envía a `/api/*`, valida la sesión o el puesto, aplica las reglas de asistencia y consulta MariaDB. El navegador no tiene acceso directo a la base de datos.

## 1. Tecnologías

| Tecnología | Responsabilidad en FyM Pass | Dónde se usa |
| --- | --- | --- |
| FastAPI | Rutas HTTP, dependencias de autorización, validación de entradas, respuestas y errores. | `aplicacion/main.py`, `modulos/*/rutas.py` |
| Uvicorn | Servidor ASGI que ejecuta la API detrás de Caddy. | `despliegue/fym_pass.service` |
| Pydantic Settings | Lee la configuración del entorno sin incluir valores privados en el código. | `aplicacion/config.py` |
| SQLAlchemy | Define entidades, sesiones, consultas, bloqueos y transacciones. | `aplicacion/models.py`, `database.py`, repositorios |
| PyMySQL | Controlador que comunica SQLAlchemy con MariaDB o MySQL. | `aplicacion/database.py` |
| Alembic | Aplica cambios versionados al esquema. | `migraciones/` |
| `argon2-cffi` | Genera y verifica los hashes de contraseña. | `aplicacion/seguridad.py` |
| `cryptography` | Cifra y descifra los respaldos mediante Fernet. | `aplicacion/administrar_seguridad.py` |
| `openpyxl` | Construye hojas de cálculo de reportes y preplanilla. | `aplicacion/infraestructura/` |
| `tzdata` | Aporta datos de zonas horarias cuando el entorno los necesita. | Cálculos de fecha y hora |

Las dependencias admitidas están en [requirements.txt](../backend/requirements.txt) y las versiones fijadas en [requirements.lock](../backend/requirements.lock). La API usa el motor `mysql+pymysql` con comprobación de conexiones antes de reutilizarlas.

## 2. Mapa funcional del backend

El primer gráfico resume las funciones del servidor en cuatro bloques. **Operación** y **gestión institucional** son ramas según la solicitud recibida; una petición no recorre necesariamente todos los cuadros. Ambas usan los mismos controles de acceso y la capa de datos.

| N.º | Función | Responsabilidad principal |
| --- | --- | --- |
| 01 | Servidor y rutas | Uvicorn ejecuta FastAPI; `main.py` incorpora las rutas, cabeceras y errores comunes. |
| 02 | Validar datos | Los esquemas Pydantic comprueban los campos recibidos antes de procesarlos. |
| 03 | Sesión y permisos | Las dependencias obtienen el usuario o puesto y comprueban si puede realizar la acción. |
| 04 | Cuentas | Acceso, contraseñas, sesiones y protección de cuentas. |
| 05 | Personas | Perfiles, estado activo y versión vigente del carnet. |
| 06 | Puestos QR | Apertura independiente de puestos y generación de códigos firmados. |
| 07 | Lectura QR | Comprobación de firma, vigencia, modalidad e identificadores repetidos. |
| 08 | Asistencia | Determinación de entrada, salida, puntualidad, tardanza o rechazo. |
| 09 | Horarios | Tramos, asignaciones, tolerancias, reglas y días no lectivos. |
| 10 | Incidencias | Registro manual con responsable y justificaciones. |
| 11 | Consultas | Diario, reportes, preplanilla y exportaciones de hoja de cálculo. |
| 12 | Repositorios | Consultas, bloqueos y transacciones con SQLAlchemy y PyMySQL. |
| 13 | MariaDB | Datos persistentes, historial y esquema versionado con Alembic. |
| 14 | Eventos | Confirmaciones del puesto, auditoría y rutas de salud operativa. |

En el código, `modulos/*/rutas.py` recibe HTTP, `esquemas.py` valida datos, `servicios.py` aplica reglas y `repositorio.py` consulta o modifica entidades. `config.py` y `database.py` preparan configuración y conexión SQL; `infraestructura/` compone los archivos exportados. Las rutas no deciden por sí solas si un QR es válido o si una persona llegó tarde: delegan esas decisiones al servicio correspondiente.

## 3. Módulos funcionales

### Acceso y seguridad

`modulos/acceso/` gestiona inicio y cierre de sesión, cambio de contraseña, consulta de la identidad, sesiones propias, restablecimiento de acceso, renovación del carnet y auditoría de seguridad. `seguridad.py` verifica contraseñas con Argon2id y resume los tokens antes de almacenarlos. La sesión llega al navegador en una cookie `HttpOnly` y `SameSite=Strict`; `Secure` se exige en producción.

La API comprueba en cada solicitud que la sesión siga vigente y que usuario, persona, sede y rol estén activos. La inactividad se aplica a las sesiones ordinarias; la opción personal de mantener la sesión omite ese límite, pero conserva el vencimiento absoluto configurado. Si la cuenta exige cambiar la contraseña inicial, el acceso a las demás operaciones se restringe hasta hacerlo. El permiso actual del usuario determina si entra como personal, operador o administrador.

### Asistencia y puestos

`modulos/asistencia/` abre y pausa puestos, entrega el QR temporal, devuelve el carnet y procesa lecturas. Cada puesto pertenece a un encargado. Varios encargados pueden operar puestos simultáneos; al reabrir, se cierra el puesto anterior de ese encargado, no los puestos ajenos.

| Modalidad | Entrada a la API | Identificación |
| --- | --- | --- |
| Persona escanea el QR temporal del puesto | `POST /api/carne/marcar` | Sesión de la persona y QR firmado del puesto. |
| Puesto escanea el QR del carnet | `POST /api/puesto/leer` | Token del puesto y QR firmado del carnet. |

El QR del puesto cambia cada 30 segundos. La API comprueba su bloque temporal antes de aceptar el marcado. El carnet se compara con su versión vigente para invalidar códigos anteriores tras una renovación.

El servicio verifica que el puesto esté abierto, que la modalidad esté habilitada y que la persona esté activa, pertenezca a la sede del punto y tenga un rol admitido. A partir del último marcado del día determina si corresponde entrada, salida o rechazo. Consulta horario, anticipación y tolerancia de la fecha. Una entrada posterior al límite de ausencia no crea un marcado y remite a administración para su justificación.

Para evitar duplicaciones, el servicio reconoce el identificador de la lectura, bloquea las filas relevantes y comprueba marcados recientes. Si se acepta, guarda un `Marcado` y un `EventoPuesto` dentro de la operación. Si una lectura identificada se rechaza durante el registro, no crea `Marcado`, pero conserva el evento de resultado y registra el rechazo de seguridad cuando corresponde. Un QR móvil vencido o mal formado se rechaza antes de ese registro.

La ventana del puesto consulta `GET /api/puesto/eventos` con un cursor. El repositorio filtra por el identificador de ese puesto; por eso la confirmación visual de una lectura no aparece en puestos de otros encargados. El resumen administrativo utiliza aparte `GET /api/asistencia/cambios` para esperar cambios de la sede y volver a consultar sus datos.

### Gestión institucional

`modulos/gestion/` administra personas, horarios, tramos, asignaciones, tolerancias, días no lectivos y reglas de sede. También construye diario, resumen, incidencias, justificaciones, historial, reportes y preplanilla estimada. El operador puede consultar la información permitida y registrar una entrada manual con motivo; las modificaciones de personas, horarios, reglas y justificaciones requieren permiso de administrador.

Las asignaciones de horario tienen vigencia por fechas. Los cambios no borran los marcados anteriores. Dar de baja a una persona desactiva persona y cuenta, revoca sus sesiones y conserva su historial. El retiro de un horario conserva la información histórica y cierra sus asignaciones según la regla vigente. Los reportes se calculan a partir de los datos del periodo consultado, no de una copia fija de la pantalla.

### Diagnóstico y exportación

`modulos/diagnostico/` ofrece `GET /api/salud` y la comprobación de base de datos para operación. No forma parte del panel visible de gestión. Las exportaciones usan `openpyxl` para generar archivos de hoja de cálculo desde los datos autorizados; `infraestructura/` mantiene la composición de esos archivos separada de las rutas.

## 4. Ciclo del QR en el backend

![Generación, validación y registro de códigos QR en el backend](backend-qr.svg)

El backend genera dos tipos de código firmado. El **QR del puesto** se forma con el identificador del puesto abierto y el bloque de tiempo actual de 30 segundos. El **QR del carnet** se forma con el identificador de la persona y la versión vigente de su carnet. En ambos casos, la API firma esos datos mediante HMAC-SHA256 con una clave secreta del servidor. El frontend recibe el valor firmado y lo dibuja como imagen QR; no genera ni conoce la firma. Si se renueva el carnet, cambia su versión y el código anterior deja de ser válido.

### Identificador y renovación del QR del puesto

Al abrir un puesto, el servicio crea una fila en `puestos_abiertos`. MariaDB asigna su `id` entero automáticamente; por ejemplo, `42`. Esa fila guarda, en campos separados, el punto de asistencia, el usuario encargado, las modalidades habilitadas y su vencimiento. El `id` no se calcula a partir del nombre ni del documento del encargado. La API también genera un **token de acceso aleatorio** para la ventana del puesto y almacena solo su resumen; ese token es distinto del `id` y no forma parte del QR visible.

Mientras el puesto `42` siga abierto, la API calcula el bloque como el tiempo Unix en segundos dividido entre 30, tomando la parte entera. Firma el valor que combina tipo de QR, `id` del puesto y bloque. En este ejemplo, los nombres de bloque y firma representan valores ilustrativos:

| Intervalo ilustrativo | Contenido simplificado | Qué cambia |
| --- | --- | --- |
| 10:00:00–10:00:29 | `fym:puesto:42:bloque-A:firma-A` | Código vigente para ese bloque. |
| 10:00:30–10:00:59 | `fym:puesto:42:bloque-B:firma-B` | Cambian bloque y firma; el `id` sigue siendo `42`. |
| 10:01:00–10:01:29 | `fym:puesto:42:bloque-C:firma-C` | Nuevo bloque y nueva firma. |

El QR **no cambia por cada asistencia**. Si una persona marca a las 10:00:12, el puesto sigue mostrando el código del primer bloque hasta las 10:00:30. El marcado crea su propio registro y evento, y el servidor comprueba la secuencia del día para evitar entradas duplicadas. Al pausar o reabrir el puesto se desactiva el registro anterior de ese encargado; la nueva apertura crea otra fila con otro `id`, por ejemplo `43`. Los puestos abiertos por otros encargados no cambian.

La ruta móvil requiere una sesión personal; la ruta de cámara requiere el token del puesto. Ambas llegan al servicio de asistencia, que comprueba firma, tipo de código, vigencia, modalidad y reglas de la jornada. Un resultado aceptado se almacena como asistencia y evento del puesto. Un rechazo identificado durante el registro conserva el evento sin inventar una entrada o salida; los códigos inválidos que fallan antes del registro devuelven un error. El [flujo de asistencia](flujo-asistencia.md) explica el recorrido desde el punto de vista de quien usa la aplicación.

## 5. Base de datos e integridad

`models.py` define las entidades de personas, usuarios, roles, sedes, horarios y asignaciones, puntos y puestos, marcados, eventos, justificaciones, sesiones y auditoría. Los repositorios emplean SQLAlchemy para consultar y escribir. La API abre una sesión SQL por solicitud y la cierra al terminar. Las operaciones que pueden competir por la misma persona o puesto usan bloqueos de fila antes de decidir el siguiente marcado.

Alembic mantiene las migraciones del esquema en `backend/migraciones/versiones/`. Su ejecución es una operación administrativa separada de iniciar la API. Los marcados de una persona dada de baja permanecen en las tablas y en los reportes históricos; la baja es lógica. Consulta [modelo de datos](modelo-datos.md) para las relaciones y reglas de conservación.

## 6. Seguridad y límites operativos

- Las rutas protegidas obtienen usuario o puesto autorizado en el backend. Las rutas administrativas comprueban además el permiso requerido.
- Las peticiones que cambian datos requieren la cabecera de aplicación; el acceso y las acciones sensibles aplican límites de intentos.
- Los QR se firman y se validan en el servidor. Las respuestas `/api/*` llevan `Cache-Control: no-store`.
- Las credenciales y claves se leen del entorno o de archivos privados excluidos de Git. La API comprueba la configuración de seguridad al iniciar en producción.
- Los respaldos cifrados y su recuperación pertenecen a las herramientas operativas, no a las rutas de uso diario.
- La PWA puede mostrar recursos públicos guardados, pero ningún marcado se confirma sin respuesta de la API y la base de datos.
