# FyM Pass

FyM Pass registra la entrada y salida de docentes y personal administrativo del Instituto de Educación Superior Técnica Finney Miller S.A.C. El personal marca con QR y consulta su asistencia; los encargados operan los puestos y la administración gestiona horarios, incidencias y reportes.

La versión 1.0.0 funciona en navegadores de escritorio y móviles, puede instalarse como aplicación web (PWA) y atiende la sede principal.

## Flujo de asistencia

![Dos formas de marcar asistencia y recibir la confirmación](docs/flujo-asistencia.svg)

Hay dos modalidades configurables: el puesto lee el QR del carnet o la persona escanea el QR dinámico del puesto desde su móvil. Ambas lecturas llegan a la API, que comprueba el código, el puesto y las reglas de asistencia antes de guardar un marcado. El resultado aparece en el puesto correspondiente y, si se escaneó desde el móvil, también en ese dispositivo. Consulta el [flujo de asistencia](docs/flujo-asistencia.md) y las [funciones por rol](docs/funcionalidades.md).

## Arquitectura

![Arquitectura por capas de FyM Pass](docs/arquitectura.svg)

El [frontend](docs/frontend.md) usa React, TypeScript y Vite. Caddy sirve los archivos compilados por HTTPS y dirige las solicitudes `/api/*` al [backend](docs/backend.md). El backend es un monolito modular con FastAPI, SQLAlchemy y PyMySQL; Alembic administra las migraciones. Solo la API accede a MariaDB, comprueba permisos y aplica las reglas del marcado. La PWA puede conservar recursos públicos para mostrar la pantalla sin conexión; marcar asistencia requiere conexión.

## 🧱 Estructura del backend

```text
backend/
├── aplicacion/
│   ├── main.py                 entrada de la API
│   ├── config.py               configuración
│   ├── database.py             conexión SQL
│   ├── models.py               modelos de datos
│   ├── seguridad.py            funciones de seguridad
│   ├── compartido/             dependencias y lógica compartida
│   ├── infraestructura/        generación de reportes
│   └── modulos/
│       ├── acceso/              cuentas, sesiones y permisos
│       ├── asistencia/          puestos, QR y marcados
│       ├── gestion/             personas, horarios y reportes
│       └── diagnostico/         rutas de salud
├── migraciones/versiones/      cambios del esquema con Alembic
├── requirements.txt            dependencias Python
├── requirements.lock           versiones fijadas
└── .env.example                variables sin credenciales
```

Los modelos y las migraciones definen el esquema; los datos operativos y los respaldos quedan fuera del repositorio. Consulta el [modelo de datos](docs/modelo-datos.md).

## 🎨 Estructura del frontend

```text
web/
├── src/
│   ├── main.tsx                montaje de React
│   ├── App.tsx                 acceso y navegación principal
│   ├── servicio.ts             comunicación con la API
│   └── *.tsx y *.css           pantallas, componentes y estilos
├── public/                    iconos, manifiesto y página sin conexión
├── pwa.ts                     configuración PWA
├── service-worker.js          caché de recursos públicos
├── vite.config.ts             configuración de Vite
└── package.json               dependencias y comandos web
```

La interfaz adapta sus secciones al permiso de cada cuenta: personal, operador o administrador.

## 📦 Requisitos técnicos

| Componente | Herramientas y librerías principales |
| --- | --- |
| Entorno | Python 3 compatible con `requirements.lock`, Node.js 22 o superior, npm y MySQL o MariaDB |
| Backend | FastAPI, Uvicorn, SQLAlchemy, PyMySQL, Pydantic Settings y Alembic |
| Seguridad y reportes | `argon2-cffi`, `cryptography`, `tzdata` y `openpyxl` |
| Frontend | React 19, React DOM, TypeScript, Vite 6 y Tailwind CSS 4 |
| Interfaz y QR | Lucide React, `qrcode.react` y `@zxing/browser` |

Las dependencias Python están en `backend/requirements.txt` y `backend/requirements.lock`. Las del frontend están en `web/package.json` y `web/package-lock.json`.

## Documentación

| Documento | Contenido |
| --- | --- |
| [Funcionalidades](docs/funcionalidades.md) | Funciones y límites de cada rol. |
| [Flujo de asistencia](docs/flujo-asistencia.md) | Modalidades QR, validación y consulta de marcados. |
| [Frontend](docs/frontend.md) | Tecnologías, pantallas, comunicación y flujo de la PWA. |
| [Backend](docs/backend.md) | Tecnologías, módulos, seguridad, persistencia y flujo de una solicitud. |
| [Modelo de datos](docs/modelo-datos.md) | Entidades, relaciones y reglas de la base de datos. |
| [Requisitos](docs/requisitos.md) | Requisitos funcionales y no funcionales de la versión 1.0.0. |
