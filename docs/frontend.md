# Frontend de FyM Pass

[← README](../README.md) · [Backend](backend.md) · [Flujo de asistencia](flujo-asistencia.md)

![Mapa funcional del frontend](frontend-mapa.svg)

El frontend es una aplicación web instalable que funciona en el navegador. Presenta el acceso personal, el puesto de asistencia y la gestión autorizada. Recibe datos y resultados de la API; no consulta MariaDB ni decide la validez de un QR, la puntualidad o los permisos finales.

## 1. Tecnologías

| Tecnología | Función en FyM Pass | Referencia |
| --- | --- | --- |
| React y React DOM | Montan las vistas y actualizan la pantalla cuando cambian los datos o el estado. | `src/main.tsx`, `src/App.tsx` |
| TypeScript | Comprueba los tipos del frontend durante la compilación. | `tsconfig.json`, `src/servicio.ts` |
| Vite | Ofrece el servidor local y crea la distribución web. | `vite.config.ts`, `package.json` |
| Tailwind CSS y CSS | Aplican estilos, tema y disposición adaptable. | `src/index.css`, `src/*.css` |
| Lucide React | Iconos de navegación y acciones. | Componentes de `src/` |
| `qrcode.react` | Dibuja como SVG el valor QR firmado que entrega la API. | `CarneVirtual.tsx`, `PuestoAsistencia.tsx` |
| `@zxing/browser` | Lee QR con la cámara del navegador. | `LectorCamara.tsx` |
| Service worker y manifiesto | Permiten instalar la web y conservar recursos públicos. | `service-worker.js`, `pwa.ts` |

Las dependencias y versiones están en [package.json](../web/package.json) y [package-lock.json](../web/package-lock.json). TypeScript y Vite participan en la construcción; el navegador ejecuta la distribución compilada.

## 2. Mapa funcional del frontend

El gráfico inicial agrupa **14 funciones**. Las pantallas son alternativas según el permiso y la acción de la persona; no se recorren todas en cada visita. Comparten el cliente HTTP, los controles de estado y las funciones PWA.

| N.º | Función | Qué hace |
| --- | --- | --- |
| 01 | Compilación | Vite prepara los recursos y TypeScript comprueba el código. |
| 02 | Inicio React | `main.tsx` monta el panel principal o la ventana independiente del puesto. |
| 03 | Sesión y ruta | `App.tsx` consulta la sesión y muestra acceso, cambio de clave o espacio autorizado. |
| 04 | Acceso personal | Muestra el carnet propio, las asistencias y el cambio de contraseña. |
| 05 | Panel encargado | Presenta resumen, diario, puesto, registros y reportes según permiso. |
| 06 | Gestión | Presenta personas, horarios, reglas, justificaciones y preplanilla cuando corresponde. |
| 07 | QR en pantalla | Convierte el valor recibido de la API en un SVG visible. |
| 08 | Cámara QR | Lee el código desde móvil o puesto sin guardar imágenes. |
| 09 | Cliente HTTP | `servicio.ts` envía solicitudes con `fetch`, cookies del mismo origen y cabecera de aplicación. |
| 10 | Errores y estado | Muestra carga, validaciones, fallos de conexión y sesión caducada. |
| 11 | Sincronización | La ventana del puesto consulta sus eventos; el panel actualiza sus datos por separado. |
| 12 | Instalación | Detecta la posibilidad de instalar la PWA y gestiona el aviso. |
| 13 | Caché pública | El service worker conserva recursos de la interfaz, nunca respuestas privadas de la API. |
| 14 | Experiencia | Aplica tema, iconos, sonido de confirmación y aviso de nueva versión. |

## 3. Componentes principales

- `main.tsx` inicia tema, sonido e instalación; registra el service worker en producción y monta `PuestoAsistencia` para `/puesto` o `Aplicacion` para las demás rutas.
- `App.tsx` recupera `/api/acceso/actual`, gestiona el formulario de acceso y el primer cambio de contraseña, y dirige a la vista que corresponde al permiso recibido. Comprueba de nuevo el permiso al recuperar el foco y mientras la página está visible.
- `EspacioPersonal.tsx` reúne `CarneVirtual.tsx` y `MisAsistencias.tsx`.
- `PanelAdministrativo.tsx` organiza el resumen, la jornada, el puesto, el registro manual, reportes, justificaciones, personas, horarios y reglas. Los componentes de gestión implementan cada pantalla.
- `ControlAsistencia.tsx` abre o pausa el puesto. La apertura crea una ventana independiente; `PuestoAsistencia.tsx` muestra el QR temporal, usa la cámara si está habilitada y consulta solo los eventos de su puesto.
- `CentroSeguridad.tsx` presenta las funciones de seguridad propias o administrativas según el permiso; `CampoClave.tsx` reúne los controles de contraseña.

La interfaz limita la navegación según el permiso recibido, pero la autorización efectiva se vuelve a comprobar en el backend. Un cambio de permiso con la sesión abierta puede cambiar el destino visible cuando la aplicación vuelve a consultar la identidad.

## 4. Recorrido de una acción en el navegador

![Recorrido de una acción en el frontend](frontend-flujo.svg)

Una pantalla React recoge la interacción, prepara la solicitud y usa `servicio.ts` para hablar con la API del mismo origen. El cliente común añade la cabecera de aplicación, incluye la cookie del navegador y convierte los errores HTTP en mensajes de la interfaz. Si la sesión caduca o se exige cambiar la contraseña, la aplicación cambia a la vista correspondiente. Una respuesta correcta actualiza el estado de React y, por tanto, la pantalla.

Este recorrido describe el **trabajo del navegador**. La creación del QR firmado, las reglas de asistencia, la autorización y el registro SQL ocurren en el [backend](backend.md).

## 5. QR y confirmaciones

En `CarneVirtual.tsx`, la aplicación solicita `GET /api/carne` y dibuja el QR recibido. Si la persona activa la cámara, `LectorCamara.tsx` lee el QR del puesto y el componente envía el valor a `POST /api/carne/marcar`. La respuesta muestra el resultado en el móvil.

En la ventana del puesto, `PuestoAsistencia.tsx` consulta `GET /api/puesto/estado` para obtener el QR temporal y su vencimiento. Si está habilitada la cámara del puesto, lee el carnet y envía su contenido a `POST /api/puesto/leer`. Para mostrar las confirmaciones, consulta `GET /api/puesto/eventos` con un cursor; el servidor devuelve únicamente los eventos de ese puesto. La lista administrativa de marcados se consulta por separado.

`qrcode.react` **solo dibuja** códigos; `@zxing/browser` **solo lee** su contenido. Ninguna de estas librerías firma el QR ni determina si una asistencia es válida. La imagen de la cámara se usa para la lectura y no se graba.

## 6. Instalación, caché y actualizaciones

`instalacionPwa.ts` observa si el navegador ofrece instalación y muestra el control correspondiente. `pwa.ts` prepara la lista y versión de los recursos públicos durante la compilación. `main.tsx` registra `service-worker.js` en producción y avisa cuando hay una versión nueva lista para activar.

El service worker guarda los archivos públicos de la distribución y la página sin conexión. No almacena respuestas `/api/*`, sesiones, carnets, fotografías privadas ni datos de asistencia. La interfaz instalada puede abrir una pantalla sin conexión; marcar o consultar datos requiere respuesta del servidor.
