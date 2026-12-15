import { useState } from "react";
import { Eye, EyeOff } from "lucide-react";

type Propiedades = {
  id: string;
  nombre: string;
  etiqueta: string;
  valor: string;
  alCambiar: (valor: string) => void;
  autocompletar: "current-password" | "new-password";
  deshabilitado?: boolean;
  longitudMinima?: number;
  enfocar?: boolean;
};

// campo de clave con control para mostrar el texto
export function CampoClave({
  id, nombre, etiqueta, valor, alCambiar, autocompletar,
  deshabilitado = false, longitudMinima, enfocar = false,
}: Propiedades) {
  const [visible, establecerVisible] = useState(false);

  return <div className="campo-clave">
    <input
      id={id}
      name={nombre}
      type={visible ? "text" : "password"}
      autoComplete={autocompletar}
      required
      minLength={longitudMinima}
      maxLength={256}
      value={valor}
      onChange={evento => alCambiar(evento.target.value)}
      disabled={deshabilitado}
      autoFocus={enfocar}
    />
    <button
      type="button"
      className="boton-texto boton-visibilidad-clave"
      aria-pressed={visible}
      aria-label={`${visible ? "Ocultar" : "Mostrar"} ${etiqueta}`}
      onClick={() => establecerVisible(actual => !actual)}
      disabled={deshabilitado}
    >
      {visible ? <Eye size={20} aria-hidden="true" /> : <EyeOff size={20} aria-hidden="true" />}
    </button>
  </div>;
}
