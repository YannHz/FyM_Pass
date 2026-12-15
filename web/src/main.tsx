import { iniciarSonido } from "./sonidos";
import { iniciarTema } from "./SelectorTema";
import { iniciarInstalacionPwa } from "./instalacionPwa";
import { PuestoAsistencia } from "./PuestoAsistencia";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { Aplicacion } from "./App";
import "./index.css";
import "./controles.css";
import "./AvisoActualizacion.css";
import "./Formularios.css";

iniciarTema();
iniciarSonido();
iniciarInstalacionPwa();

if (
  import.meta.env.PROD &&
  "serviceWorker" in navigator &&
  window.isSecureContext
) {
  let registro: ServiceWorkerRegistration | null = null;
  let controladorAnterior = navigator.serviceWorker.controller;
  let recargarAlActualizar = false;
  let aviso: HTMLDivElement | null = null;
  const mostrarAviso = () => {
    if (aviso) return;
    aviso = document.createElement("div");
    aviso.className = "aviso-actualizacion";
    aviso.setAttribute("role", "status");
    const texto = document.createElement("span");
    texto.textContent = "Hay una nueva versión de FyM Pass.";
    const boton = document.createElement("button");
    boton.type = "button";
    boton.textContent = "Actualizar ahora";
    boton.addEventListener("click", () => {
      if (registro?.waiting) {
        recargarAlActualizar = true;
        boton.disabled = true;
        registro.waiting.postMessage({ tipo: "activar" });
      } else location.reload();
    });
    aviso.replaceChildren(texto, boton);
    document.body.append(aviso);
  };
  navigator.serviceWorker.addEventListener("controllerchange", () => {
    const controladorActual = navigator.serviceWorker.controller;
    const versionAnterior = controladorAnterior !== null;
    controladorAnterior = controladorActual;
    if (!controladorActual || !versionAnterior) return;
    if (recargarAlActualizar) location.reload();
    else mostrarAviso();
  });
  window.addEventListener("load", () => {
    void navigator.serviceWorker
      .register("/service-worker.js", { updateViaCache: "none" })
      .then((nuevoRegistro) => {
        registro = nuevoRegistro;
        const observarInstalacion = () => {
          const instalando = nuevoRegistro.installing;
          if (!instalando) return;
          const comprobarEstado = () => {
            if (instalando.state === "installed" && navigator.serviceWorker.controller)
              mostrarAviso();
          };
          instalando.addEventListener("statechange", comprobarEstado);
          comprobarEstado();
        };
        if (nuevoRegistro.waiting && navigator.serviceWorker.controller) mostrarAviso();
        nuevoRegistro.addEventListener("updatefound", observarInstalacion);
        observarInstalacion();
      })
      .catch(() => {});
  });
}

// entrada web -> puesto de asistencia o aplicacion principal
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {window.location.pathname === "/puesto" ? (
      <PuestoAsistencia />
    ) : (
      <Aplicacion />
    )}
  </StrictMode>,
);
