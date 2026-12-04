from sqlalchemy import select, func
from ...models import (
    Rol,
    Persona,
    Usuario,
    SesionAcceso,
    Horario,
    TramoHorario,
    AsignacionHorario,
    ToleranciaRol,
    PuntoAsistencia,
    Marcado,
    Justificacion,
    DiaNoLectivo,
    ReglaSede,
    TarifaDocente,
    Dispositivo,
    Auditoria,
)
from ...compartido.repositorio import RepositorioBase


# consulta el catalogo y los historiales administrativos
class RepositorioGestion(RepositorioBase):

    def usuario_disponible(self, nombre):
        return self._base.scalar(select(Usuario.id).where(Usuario.nombre_usuario == nombre)) is None

    def revocar_sesiones(self, cuenta):
        # cierra todas las sesiones del usuario tras cambiar la contrasena
        sesiones = self._base.scalars(
            select(SesionAcceso).where(SesionAcceso.usuario_id == cuenta.id)
        ).all()
        for sesion in sesiones:
            self._base.delete(sesion)

    def asignaciones_desde(self, fecha, persona):
        return self._base.scalars(select(AsignacionHorario).where(
            AsignacionHorario.persona_id == persona.id,
            AsignacionHorario.vigente_hasta.is_(None) | (AsignacionHorario.vigente_hasta >= fecha)
        ).with_for_update().execution_options(populate_existing=True)).all()

    def bloquear_horario(self, identificador):
        return self._base.scalar(select(Horario).where(Horario.id == identificador).with_for_update())

    def horario_tiene_asignaciones(self, identificador, bloquear=False):
        personas = select(AsignacionHorario.id).where(AsignacionHorario.horario_id == identificador).limit(1)
        persona = self._base.scalar(personas.with_for_update() if bloquear else personas)
        return persona is not None

    def asignaciones_del_horario(self, identificador):
        return self._base.scalars(
            select(AsignacionHorario).where(AsignacionHorario.horario_id == identificador).with_for_update()
        ).all()

    def asignaciones_de_persona(self, identificador):
        return self._base.scalars(
            select(AsignacionHorario).where(AsignacionHorario.persona_id == identificador).with_for_update()
        ).all()

    def eliminar_tramos(self, identificador):
        for tramo in self._base.scalars(select(TramoHorario).where(TramoHorario.horario_id == identificador).with_for_update()).all():
            self.eliminar(tramo)
        self.sincronizar()

    def regla_de_sede(self, sede):
        return self._base.scalar(select(ReglaSede).where(ReglaSede.sede_id == sede))

    def asignacion_vigente(self, fecha, persona):
        return self._base.scalar(
            select(AsignacionHorario)
            .where(
                AsignacionHorario.persona_id == persona.id,
                AsignacionHorario.vigente_desde <= fecha,
                AsignacionHorario.vigente_hasta.is_(None)
                | (AsignacionHorario.vigente_hasta >= fecha),
            )
            .order_by(AsignacionHorario.vigente_desde.desc())
        )

    def tramos_del_dia(self, fecha, horario):
        return self._base.scalars(
            select(TramoHorario)
            .where(
                TramoHorario.horario_id == horario.id,
                TramoHorario.dia_semana == fecha.weekday(),
            )
            .order_by(TramoHorario.hora_entrada)
        ).all()

    def horarios_del_intervalo(self, personas, desde, hasta):
        identificadores = [persona.id for persona in personas]
        if not identificadores:
            return [], [], []
        asignaciones = self._base.scalars(
            select(AsignacionHorario)
            .where(
                AsignacionHorario.persona_id.in_(identificadores),
                AsignacionHorario.vigente_desde <= hasta,
                AsignacionHorario.vigente_hasta.is_(None)
                | (AsignacionHorario.vigente_hasta >= desde),
            )
            .order_by(
                AsignacionHorario.persona_id,
                AsignacionHorario.vigente_desde.desc(),
                AsignacionHorario.id.desc(),
            )
        ).all()
        horarios_ids = {asignacion.horario_id for asignacion in asignaciones}
        if not horarios_ids:
            return asignaciones, [], []
        horarios = self._base.scalars(
            select(Horario).where(Horario.id.in_(horarios_ids))
        ).all()
        tramos = self._base.scalars(
            select(TramoHorario)
            .where(TramoHorario.horario_id.in_(horarios_ids))
            .order_by(
                TramoHorario.horario_id,
                TramoHorario.dia_semana,
                TramoHorario.hora_entrada,
            )
        ).all()
        return asignaciones, horarios, tramos

    def tolerancia_vigente(self, local, persona):
        return self._base.scalar(
            select(ToleranciaRol)
            .where(
                ToleranciaRol.rol_id == persona.rol_id,
                ToleranciaRol.vigente_desde <= local.date(),
                ToleranciaRol.vigente_hasta.is_(None)
                | (ToleranciaRol.vigente_hasta >= local.date()),
            )
            .order_by(ToleranciaRol.vigente_desde.desc())
        )

    def datos_del_catalogo(self, sede):
        personas = self._base.scalars(
            select(Persona).where(Persona.sede_id == sede).order_by(Persona.apellidos)
        ).all()
        roles = self._base.scalars(select(Rol)).all()
        cuentas = self._base.scalars(
            select(Usuario).join(Persona).where(Persona.sede_id == sede)
        ).all()
        asignaciones = self._base.execute(
            select(AsignacionHorario, Persona)
            .join(Persona, Persona.id == AsignacionHorario.persona_id)
            .where(Persona.sede_id == sede)
            .order_by(Persona.apellidos, Persona.nombres, AsignacionHorario.vigente_desde)
        ).all()
        tarifas = self._base.scalars(
            select(TarifaDocente).join(Persona).where(Persona.sede_id == sede)
        ).all()
        horarios = self._base.scalars(select(Horario).where(Horario.sede_id == sede)).all()
        tramos = self._base.scalars(
            select(TramoHorario).join(Horario).where(Horario.sede_id == sede)
            .order_by(TramoHorario.dia_semana, TramoHorario.hora_entrada)
        ).all()
        return personas, roles, cuentas, asignaciones, tarifas, horarios, tramos, self.bajas_de_sede(sede)

    def bajas_de_sede(self, sede):
        return self._base.execute(
            select(Auditoria, Usuario.nombre_usuario)
            .join(Persona, Persona.id == Auditoria.entidad_id)
            .join(Usuario, Usuario.id == Auditoria.usuario_id)
            .where(
                Persona.sede_id == sede,
                Auditoria.entidad == "personas",
                Auditoria.accion == "dar_baja_persona",
            )
            .order_by(Auditoria.id.desc())
        ).all()

    def cuenta_de_persona(self, persona):
        return self._base.scalar(
            select(Usuario).where(Usuario.persona_id == persona.id)
        )

    def tarifa_de_persona(self, persona):
        return self._base.scalar(
            select(TarifaDocente).where(TarifaDocente.persona_id == persona.id)
        )

    def tolerancia_del_catalogo(self, hoy, rol):
        return self._base.scalar(
            select(ToleranciaRol)
            .where(
                ToleranciaRol.rol_id == rol.id,
                ToleranciaRol.vigente_desde <= hoy,
                ToleranciaRol.vigente_hasta.is_(None)
                | (ToleranciaRol.vigente_hasta >= hoy),
            )
            .order_by(ToleranciaRol.vigente_desde.desc())
        )

    def tramos_del_horario(self, horario):
        return self._base.scalars(
            select(TramoHorario)
            .where(TramoHorario.horario_id == horario.id)
            .order_by(TramoHorario.dia_semana, TramoHorario.hora_entrada)
        ).all()

    def dias_no_lectivos(self, sede):
        return self._base.scalars(
            select(DiaNoLectivo)
            .where(DiaNoLectivo.sede_id == sede)
            .order_by(DiaNoLectivo.fecha)
        ).all()

    def dispositivos_de_sede(self, sede):
        return self._base.scalars(
            select(Dispositivo).where(Dispositivo.sede_id == sede)
        ).all()

    def asignaciones_abiertas(self, persona):
        return self._base.scalars(
            select(AsignacionHorario).where(
                AsignacionHorario.persona_id == persona.id,
                AsignacionHorario.vigente_hasta.is_(None),
            )
        ).all()

    def personas_con_marcados(self, sede, inicio, fin):
        return self._base.scalars(
            select(Persona)
            .join(Marcado, Marcado.persona_id == Persona.id)
            .where(Persona.sede_id == sede.id, Marcado.ocurrido_en >= inicio, Marcado.ocurrido_en < fin)
            .distinct()
        ).all()

    def personas_del_diario(self, sede, persona_id=None):
        return self._base.scalars(
            select(Persona).where(Persona.sede_id == sede.id, *([Persona.id == persona_id] if persona_id is not None else []))
        ).all()

    def marcados_del_intervalo(self, fin, inicio, sede, persona_id=None):
        return self._base.scalars(
            select(Marcado)
            .join(Persona)
            .where(
                Persona.sede_id == sede.id,
                *([Persona.id == persona_id] if persona_id is not None else []),
                Marcado.ocurrido_en >= inicio,
                Marcado.ocurrido_en < fin,
            )
            .order_by(Marcado.ocurrido_en)
        ).all()

    def dias_no_lectivos_del_intervalo(self, desde, hasta, sede):
        return self._base.scalars(
            select(DiaNoLectivo).where(
                DiaNoLectivo.sede_id == sede.id,
                DiaNoLectivo.fecha >= desde,
                DiaNoLectivo.fecha <= hasta,
            )
        ).all()

    def justificaciones_aprobadas(self, desde, hasta, sede, persona_id=None):
        return self._base.scalars(
            select(Justificacion)
            .join(Persona)
            .where(
                Persona.sede_id == sede.id,
                *([Persona.id == persona_id] if persona_id is not None else []),
                Justificacion.estado == "aprobada",
                Justificacion.fecha >= desde,
                Justificacion.fecha <= hasta,
            )
        ).all()

    def justificaciones_pendientes(self, sede_consulta):
        return self._base.scalars(
            select(Justificacion)
            .join(Persona)
            .where(
                Persona.sede_id == sede_consulta, Justificacion.estado == "pendiente"
            )
        ).all()

    def bloquear_persona(self, persona):
        return self._base.execute(
            select(Persona).where(Persona.id == persona.id).with_for_update().execution_options(populate_existing=True)
        ).scalar_one()

    def marcado_por_evento(self, datos):
        return self._base.scalar(
            select(Marcado).where(
                Marcado.identificador_evento == datos.identificador_evento
            )
        )

    def marcados_de_persona(self, fin, inicio, persona):
        return self._base.scalars(
            select(Marcado).where(
                Marcado.persona_id == persona.id,
                Marcado.ocurrido_en >= inicio,
                Marcado.ocurrido_en < fin,
            ).with_for_update()
        ).all()

    def primer_punto_de_sede(self, PuntoAsistencia, persona):
        return self._base.scalar(
            select(PuntoAsistencia)
            .where(
                PuntoAsistencia.sede_id == persona.sede_id,
                PuntoAsistencia.activo.is_(True),
            )
            .order_by(PuntoAsistencia.id)
        )

    def justificaciones_de_sede(self, sede_consulta):
        return self._base.execute(
            select(Justificacion, Persona)
            .join(Persona)
            .where(Persona.sede_id == sede_consulta)
            .order_by(Justificacion.id.desc())
        ).all()

    def pagina_justificaciones(self, sede_consulta, pagina, por_pagina):
        filtro = Persona.sede_id == sede_consulta
        total = self._base.scalar(select(func.count(Justificacion.id)).join(Persona).where(filtro)) or 0
        filas = self._base.execute(
            select(Justificacion, Persona).join(Persona).where(filtro)
            .order_by(Justificacion.id.desc())
            .offset((pagina - 1) * por_pagina).limit(por_pagina)
        ).all()
        return total, filas

    def bloquear_tolerancia(self, hoy, identificador):
        return self._base.scalar(
            select(ToleranciaRol)
            .where(
                ToleranciaRol.rol_id == identificador,
                ToleranciaRol.vigente_desde <= hoy,
                ToleranciaRol.vigente_hasta.is_(None)
                | (ToleranciaRol.vigente_hasta >= hoy),
            )
            .order_by(ToleranciaRol.vigente_desde.desc())
            .with_for_update()
        )

    def dia_no_lectivo(self, datos, sede):
        return self._base.scalar(
            select(DiaNoLectivo).where(
                DiaNoLectivo.sede_id == sede, DiaNoLectivo.fecha == datos.fecha
            )
        )

    def docentes_de_sede(self, sede_consulta):
        return self._base.scalars(
            select(Persona)
            .join(Rol)
            .where(Persona.sede_id == sede_consulta, Rol.codigo == "docente")
        ).all()

    def tarifa_del_docente(self, docente):
        return self._base.scalar(
            select(TarifaDocente).where(TarifaDocente.persona_id == docente.id)
        )

    def historial_de_marcados(self, fin, inicio, sede, pagina=1, por_pagina=50, modalidad=None):
        filtros = (
            Persona.sede_id == sede.id,
            Marcado.ocurrido_en >= inicio,
            Marcado.ocurrido_en < fin,
        )
        if modalidad:
            filtros += (Marcado.modalidad == modalidad,)
        total = self._base.scalar(
            select(func.count(Marcado.id)).join(Persona).where(*filtros)
        ) or 0
        filas = self._base.execute(
            select(Marcado, Persona, Usuario.nombre_usuario)
            .join(Persona, Marcado.persona_id == Persona.id)
            .outerjoin(Usuario, Marcado.registrado_por_id == Usuario.id)
            .where(*filtros)
            .order_by(Marcado.ocurrido_en.desc(), Marcado.id.desc())
            .offset((pagina - 1) * por_pagina).limit(por_pagina)
        ).all()
        return total, filas
