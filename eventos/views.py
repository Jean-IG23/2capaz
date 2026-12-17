import csv
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import (
    AcreditacionForm,
    DeporteForm,
    EncuentroForm,
    EquipoForm,
    EventoForm,
    ParticipanteForm,
    SancionForm,
    SedeForm,
)
from .layer_bridge import LayerBridge
from .models import (
    AcreditacionCheckIn,
    Deporte,
    Encuentro,
    Equipo,
    Evento,
    Participante,
    SancionIncidencia,
    Sede,
)
from .services import (
    AcreditacionService,
    DeporteService,
    EncuentroService,
    EquipoService,
    EventoService,
    ParticipanteService,
    ReporteService,
    SancionService,
    SedeService,
)


def _mensaje_error(exc: ValidationError) -> str:
    return '; '.join(exc.messages) if hasattr(exc, 'messages') else str(exc)


class ServiceDeleteMixin:
    """Mixin para delegar eliminaciones en DeleteView (Django 4.2) a la capa de servicios."""

    service_name = ''

    def form_valid(self, form):
        try:
            obj_id = self.kwargs.get('pk')
            LayerBridge.ejecutar(self.service_name, 'eliminar', **{self._id_param(): obj_id})
            messages.success(self.request, self.success_message)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
        return redirect(self.success_url)

    def _id_param(self) -> str:
        raise NotImplementedError


# ==================== VISTAS PARA DEPORTES ====================

class DeporteListView(ListView):
    """Vista para listar todos los deportes"""
    model = Deporte
    template_name = 'eventos/lista_deportes.html'
    context_object_name = 'deportes'

    def get_queryset(self):
        return DeporteService.obtener_todos()


class DeporteCreateView(CreateView):
    """Vista para crear un nuevo deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            nombre = form.cleaned_data['nombre']
            descripcion = form.cleaned_data.get('descripcion', '')
            LayerBridge.ejecutar('DeporteService', 'crear', nombre=nombre, descripcion=descripcion)
            messages.success(self.request, f'Deporte "{nombre}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class DeporteDetailView(DetailView):
    """Vista para ver los detalles de un deporte"""
    model = Deporte
    template_name = 'eventos/detalle_deporte.html'
    context_object_name = 'deporte'

    def get_object(self):
        deporte = DeporteService.obtener_por_id(self.kwargs.get('pk'))
        if not deporte:
            messages.error(self.request, 'Deporte no encontrado.')
            return None
        return deporte

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = EventoService.obtener_por_deporte(self.object.id)
            context['equipos'] = EquipoService.obtener_por_deporte(self.object.id)
        return context


class DeporteUpdateView(UpdateView):
    """Vista para actualizar un deporte"""
    model = Deporte
    form_class = DeporteForm
    template_name = 'eventos/crear_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')

    def form_valid(self, form):
        try:
            LayerBridge.ejecutar(
                'DeporteService',
                'actualizar',
                deporte_id=self.kwargs.get('pk'),
                nombre=form.cleaned_data.get('nombre'),
                descripcion=form.cleaned_data.get('descripcion'),
            )
            messages.success(self.request, 'Deporte actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class DeporteDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar un deporte"""
    model = Deporte
    template_name = 'eventos/eliminar_deporte.html'
    success_url = reverse_lazy('eventos:lista_deportes')
    service_name = 'DeporteService'
    success_message = 'Deporte eliminado exitosamente.'

    def _id_param(self) -> str:
        return 'deporte_id'


# ==================== VISTAS PARA SEDES / ESCENARIOS ====================

class SedeListView(ListView):
    """Vista para listar todas las sedes y escenarios deportivos"""
    model = Sede
    template_name = 'eventos/lista_sedes.html'
    context_object_name = 'sedes'

    def get_queryset(self):
        return SedeService.obtener_todas()


class SedeCreateView(CreateView):
    """Vista para crear una nueva sede"""
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'SedeService',
                'crear',
                nombre=cd['nombre'],
                tipo=cd['tipo'],
                direccion=cd['direccion'],
                ciudad=cd['ciudad'],
                capacidad=cd['capacidad'],
                disponible=cd['disponible'],
                observaciones=cd.get('observaciones', ''),
            )
            messages.success(self.request, f'Sede "{cd["nombre"]}" creada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class SedeDetailView(DetailView):
    """Vista para ver el detalle de una sede"""
    model = Sede
    template_name = 'eventos/detalle_sede.html'
    context_object_name = 'sede'

    def get_object(self):
        sede = SedeService.obtener_por_id(self.kwargs.get('pk'))
        if not sede:
            messages.error(self.request, 'Sede no encontrada.')
            return None
        return sede

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['encuentros'] = EncuentroService.obtener_filtrados(sede_id=self.object.id)
        return context


class SedeUpdateView(UpdateView):
    """Vista para actualizar una sede"""
    model = Sede
    form_class = SedeForm
    template_name = 'eventos/crear_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'SedeService',
                'actualizar',
                sede_id=self.kwargs.get('pk'),
                nombre=cd.get('nombre'),
                tipo=cd.get('tipo'),
                direccion=cd.get('direccion'),
                ciudad=cd.get('ciudad'),
                capacidad=cd.get('capacidad'),
                disponible=cd.get('disponible'),
                observaciones=cd.get('observaciones'),
            )
            messages.success(self.request, 'Sede actualizada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class SedeDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar una sede"""
    model = Sede
    template_name = 'eventos/eliminar_sede.html'
    success_url = reverse_lazy('eventos:lista_sedes')
    service_name = 'SedeService'
    success_message = 'Sede eliminada exitosamente.'

    def _id_param(self) -> str:
        return 'sede_id'


# ==================== VISTAS PARA EQUIPOS / CLUBES ====================

class EquipoListView(ListView):
    """Vista para listar todos los equipos"""
    model = Equipo
    template_name = 'eventos/lista_equipos.html'
    context_object_name = 'equipos'

    def get_queryset(self):
        return EquipoService.obtener_todos()


class EquipoCreateView(CreateView):
    """Vista para crear un nuevo equipo"""
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'EquipoService',
                'crear',
                nombre=cd['nombre'],
                deporte_id=cd['deporte'].id,
                ciudad=cd['ciudad'],
                fecha_fundacion=cd.get('fecha_fundacion'),
                sigla=cd.get('sigla'),
                entrenador=cd.get('entrenador'),
                estado=cd.get('estado', 'ACTIVO'),
            )
            messages.success(self.request, f'Equipo "{cd["nombre"]}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EquipoDetailView(DetailView):
    """Vista para ver los detalles de un equipo"""
    model = Equipo
    template_name = 'eventos/detalle_equipo.html'
    context_object_name = 'equipo'

    def get_object(self):
        equipo = EquipoService.obtener_por_id(self.kwargs.get('pk'))
        if not equipo:
            messages.error(self.request, 'Equipo no encontrado.')
            return None
        return equipo

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['miembros'] = self.object.miembros.all()
        return context


class EquipoUpdateView(UpdateView):
    """Vista para actualizar un equipo"""
    model = Equipo
    form_class = EquipoForm
    template_name = 'eventos/crear_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'EquipoService',
                'actualizar',
                equipo_id=self.kwargs.get('pk'),
                nombre=cd.get('nombre'),
                deporte_id=cd.get('deporte').id if cd.get('deporte') else None,
                ciudad=cd.get('ciudad'),
                fecha_fundacion=cd.get('fecha_fundacion'),
                sigla=cd.get('sigla'),
                entrenador=cd.get('entrenador'),
                estado=cd.get('estado'),
            )
            messages.success(self.request, 'Equipo actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EquipoDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar un equipo"""
    model = Equipo
    template_name = 'eventos/eliminar_equipo.html'
    success_url = reverse_lazy('eventos:lista_equipos')
    service_name = 'EquipoService'
    success_message = 'Equipo eliminado exitosamente.'

    def _id_param(self) -> str:
        return 'equipo_id'


# ==================== VISTAS PARA PARTICIPANTES ====================

class ParticipanteListView(ListView):
    """Vista para listar todos los participantes"""
    model = Participante
    template_name = 'eventos/lista_participantes.html'
    context_object_name = 'participantes'

    def get_queryset(self):
        return ParticipanteService.obtener_todos()


class ParticipanteCreateView(CreateView):
    """Vista para crear un nuevo participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            equipo = cd.get('equipo')
            LayerBridge.ejecutar(
                'ParticipanteService',
                'crear',
                nombre=cd['nombre'],
                apellido=cd['apellido'],
                email=cd['email'],
                telefono=cd.get('telefono', ''),
                equipo_id=equipo.id if equipo else None,
            )
            messages.success(self.request, f'Participante "{cd["nombre"]} {cd["apellido"]}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class ParticipanteDetailView(DetailView):
    """Vista para ver los detalles de un participante"""
    model = Participante
    template_name = 'eventos/detalle_participante.html'
    context_object_name = 'participante'

    def get_object(self):
        participante = ParticipanteService.obtener_por_id(self.kwargs.get('pk'))
        if not participante:
            messages.error(self.request, 'Participante no encontrado.')
            return None
        return participante

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['eventos'] = self.object.eventos.all()
        return context


class ParticipanteUpdateView(UpdateView):
    """Vista para actualizar un participante"""
    model = Participante
    form_class = ParticipanteForm
    template_name = 'eventos/crear_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            equipo = cd.get('equipo')
            LayerBridge.ejecutar(
                'ParticipanteService',
                'actualizar',
                participante_id=self.kwargs.get('pk'),
                nombre=cd.get('nombre'),
                apellido=cd.get('apellido'),
                email=cd.get('email'),
                telefono=cd.get('telefono'),
                equipo_id=equipo.id if equipo else None,
                actualizar_equipo=True,
            )
            messages.success(self.request, 'Participante actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class ParticipanteDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar un participante"""
    model = Participante
    template_name = 'eventos/eliminar_participante.html'
    success_url = reverse_lazy('eventos:lista_participantes')
    service_name = 'ParticipanteService'
    success_message = 'Participante eliminado exitosamente.'

    def _id_param(self) -> str:
        return 'participante_id'


# ==================== VISTAS PARA EVENTOS ====================

class EventoListView(ListView):
    """Vista para listar todos los eventos"""
    model = Evento
    template_name = 'eventos/lista_eventos.html'
    context_object_name = 'eventos'

    def get_queryset(self):
        return EventoService.obtener_todos()


class EventoCreateView(CreateView):
    """Vista para crear un nuevo evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            sede = cd.get('sede')
            LayerBridge.ejecutar(
                'EventoService',
                'crear',
                nombre=cd['nombre'],
                deporte_id=cd['deporte'].id,
                fecha=cd['fecha'],
                lugar=cd['lugar'],
                descripcion=cd.get('descripcion', ''),
                sede_id=sede.id if sede else None,
            )
            messages.success(self.request, f'Evento "{cd["nombre"]}" creado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EventoDetailView(DetailView):
    """Vista para ver los detalles de un evento"""
    model = Evento
    template_name = 'eventos/detalle_evento.html'
    context_object_name = 'evento'

    def get_object(self):
        evento = EventoService.obtener_por_id(self.kwargs.get('pk'))
        if not evento:
            messages.error(self.request, 'Evento no encontrado.')
            return None
        return evento

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object:
            context['participantes'] = self.object.participantes.all()
            context['todos_participantes'] = ParticipanteService.obtener_todos()
            context['encuentros'] = EncuentroService.obtener_filtrados(evento_id=self.object.id)
        return context


class EventoUpdateView(UpdateView):
    """Vista para actualizar un evento"""
    model = Evento
    form_class = EventoForm
    template_name = 'eventos/crear_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            sede = cd.get('sede')
            LayerBridge.ejecutar(
                'EventoService',
                'actualizar',
                evento_id=self.kwargs.get('pk'),
                nombre=cd.get('nombre'),
                deporte_id=cd.get('deporte').id if cd.get('deporte') else None,
                fecha=cd.get('fecha'),
                lugar=cd.get('lugar'),
                descripcion=cd.get('descripcion'),
                sede_id=sede.id if sede else None,
                actualizar_sede=True,
            )
            messages.success(self.request, 'Evento actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EventoDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar un evento"""
    model = Evento
    template_name = 'eventos/eliminar_evento.html'
    success_url = reverse_lazy('eventos:lista_eventos')
    service_name = 'EventoService'
    success_message = 'Evento eliminado exitosamente.'

    def _id_param(self) -> str:
        return 'evento_id'


def evento_inscribir_participante(request, pk):
    """Inscribir un participante a un evento desde la capa de presentación."""
    if request.method == 'POST':
        participante_id = request.POST.get('participante_id')
        numero_inscripcion = request.POST.get('numero_inscripcion', '').strip() or None
        try:
            if not participante_id:
                raise ValidationError("Debe seleccionar un participante")
            LayerBridge.ejecutar(
                'EventoService',
                'inscribir_participante',
                evento_id=pk,
                participante_id=int(participante_id),
                numero_inscripcion=numero_inscripcion,
            )
            messages.success(request, 'Participante inscrito correctamente al evento.')
        except (ValidationError, ValueError) as exc:
            messages.error(request, _mensaje_error(exc) if isinstance(exc, ValidationError) else str(exc))
    return redirect('eventos:detalle_evento', pk=pk)


# ==================== VISTAS PARA CALENDARIO Y ENCUENTROS ====================

class EncuentroListView(ListView):
    """Vista de calendario y programación de encuentros"""
    model = Encuentro
    template_name = 'eventos/lista_encuentros.html'
    context_object_name = 'encuentros'

    def get_queryset(self):
        evento_id = self.request.GET.get('evento')
        sede_id = self.request.GET.get('sede')
        estado = self.request.GET.get('estado')
        return EncuentroService.obtener_filtrados(
            evento_id=int(evento_id) if evento_id else None,
            sede_id=int(sede_id) if sede_id else None,
            estado=estado or None,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['eventos'] = EventoService.obtener_todos()
        context['sedes'] = SedeService.obtener_todas()
        context['estados'] = Encuentro.ESTADO_CHOICES
        context['filtro_evento'] = self.request.GET.get('evento', '')
        context['filtro_sede'] = self.request.GET.get('sede', '')
        context['filtro_estado'] = self.request.GET.get('estado', '')
        return context


class EncuentroCreateView(CreateView):
    """Vista para programar un nuevo encuentro"""
    model = Encuentro
    form_class = EncuentroForm
    template_name = 'eventos/crear_encuentro.html'
    success_url = reverse_lazy('eventos:lista_encuentros')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'EncuentroService',
                'programar',
                evento_id=cd['evento'].id,
                sede_id=cd['sede'].id,
                equipo_local_id=cd['equipo_local'].id,
                equipo_visitante_id=cd['equipo_visitante'].id,
                fecha_hora=cd['fecha_hora'],
                duracion_minutos=cd['duracion_minutos'],
                jornada=cd.get('jornada'),
                observaciones=cd.get('observaciones'),
            )
            messages.success(self.request, 'Encuentro programado exitosamente en el calendario.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EncuentroDetailView(DetailView):
    """Vista de detalle de encuentro"""
    model = Encuentro
    template_name = 'eventos/detalle_encuentro.html'
    context_object_name = 'encuentro'

    def get_object(self):
        encuentro = EncuentroService.obtener_por_id(self.kwargs.get('pk'))
        if not encuentro:
            messages.error(self.request, 'Encuentro no encontrado.')
            return None
        return encuentro


class EncuentroUpdateView(UpdateView):
    """Vista para actualizar encuentro o registrar marcador"""
    model = Encuentro
    form_class = EncuentroForm
    template_name = 'eventos/crear_encuentro.html'
    success_url = reverse_lazy('eventos:lista_encuentros')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'EncuentroService',
                'actualizar',
                encuentro_id=self.kwargs.get('pk'),
                evento_id=cd['evento'].id,
                sede_id=cd['sede'].id,
                equipo_local_id=cd['equipo_local'].id,
                equipo_visitante_id=cd['equipo_visitante'].id,
                fecha_hora=cd['fecha_hora'],
                duracion_minutos=cd['duracion_minutos'],
                jornada=cd.get('jornada'),
                estado=cd.get('estado'),
                marcador_local=cd.get('marcador_local'),
                marcador_visitante=cd.get('marcador_visitante'),
                observaciones=cd.get('observaciones'),
            )
            messages.success(self.request, 'Encuentro actualizado exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class EncuentroDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar un encuentro"""
    model = Encuentro
    template_name = 'eventos/eliminar_encuentro.html'
    success_url = reverse_lazy('eventos:lista_encuentros')
    service_name = 'EncuentroService'
    success_message = 'Encuentro eliminado del calendario.'

    def _id_param(self) -> str:
        return 'encuentro_id'


# ==================== VISTAS PARA ASISTENCIA Y CHECK-IN ====================

class AcreditacionListView(ListView):
    """Vista para control de asistencia y acreditaciones (Check-in)"""
    model = AcreditacionCheckIn
    template_name = 'eventos/lista_acreditaciones.html'
    context_object_name = 'acreditaciones'

    def get_queryset(self):
        evento_id = self.request.GET.get('evento')
        estado = self.request.GET.get('estado')
        return AcreditacionService.obtener_todas(
            evento_id=int(evento_id) if evento_id else None,
            estado=estado or None,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['eventos'] = EventoService.obtener_todos()
        context['estados'] = AcreditacionCheckIn.ESTADO_CHOICES
        context['filtro_evento'] = self.request.GET.get('evento', '')
        context['filtro_estado'] = self.request.GET.get('estado', '')
        return context


class AcreditacionCreateView(CreateView):
    """Vista para emitir una nueva acreditación"""
    model = AcreditacionCheckIn
    form_class = AcreditacionForm
    template_name = 'eventos/crear_acreditacion.html'
    success_url = reverse_lazy('eventos:lista_acreditaciones')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'AcreditacionService',
                'acreditar',
                evento_id=cd['evento'].id,
                participante_id=cd['participante'].id,
                rol=cd['rol'],
                equipo_id=cd['equipo'].id if cd.get('equipo') else None,
                encuentro_id=cd['encuentro'].id if cd.get('encuentro') else None,
                codigo_acreditacion=cd.get('codigo_acreditacion') or None,
                observaciones=cd.get('observaciones'),
            )
            messages.success(self.request, 'Acreditación emitida exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class AcreditacionDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar una acreditación"""
    model = AcreditacionCheckIn
    template_name = 'eventos/eliminar_acreditacion.html'
    success_url = reverse_lazy('eventos:lista_acreditaciones')
    service_name = 'AcreditacionService'
    success_message = 'Acreditación eliminada exitosamente.'

    def _id_param(self) -> str:
        return 'acreditacion_id'


def realizar_checkin_view(request, pk):
    """Acción de Check-in presencial ejecutada en la capa de negocio."""
    if request.method == 'POST':
        try:
            LayerBridge.ejecutar('AcreditacionService', 'realizar_checkin', acreditacion_id=pk)
            messages.success(request, 'Check-in registrado correctamente.')
        except ValidationError as exc:
            messages.error(request, _mensaje_error(exc))
    return redirect('eventos:lista_acreditaciones')


def marcar_ausente_view(request, pk):
    """Marcar inasistencia en una acreditación."""
    if request.method == 'POST':
        try:
            LayerBridge.ejecutar('AcreditacionService', 'marcar_ausente', acreditacion_id=pk)
            messages.warning(request, 'Participante marcado como ausente.')
        except ValidationError as exc:
            messages.error(request, _mensaje_error(exc))
    return redirect('eventos:lista_acreditaciones')


# ==================== VISTAS PARA SANCIONES E INCIDENCIAS ====================

class SancionListView(ListView):
    """Vista para listar sanciones e incidencias"""
    model = SancionIncidencia
    template_name = 'eventos/lista_sanciones.html'
    context_object_name = 'sanciones'

    def get_queryset(self):
        evento_id = self.request.GET.get('evento')
        estado = self.request.GET.get('estado')
        gravedad = self.request.GET.get('gravedad')
        return SancionService.obtener_todas(
            evento_id=int(evento_id) if evento_id else None,
            estado=estado or None,
            gravedad=gravedad or None,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['eventos'] = EventoService.obtener_todos()
        context['estados'] = SancionIncidencia.ESTADO_CHOICES
        context['gravedades'] = SancionIncidencia.GRAVEDAD_CHOICES
        context['filtro_evento'] = self.request.GET.get('evento', '')
        context['filtro_estado'] = self.request.GET.get('estado', '')
        context['filtro_gravedad'] = self.request.GET.get('gravedad', '')
        return context


class SancionCreateView(CreateView):
    """Vista para registrar una nueva sanción o incidencia"""
    model = SancionIncidencia
    form_class = SancionForm
    template_name = 'eventos/crear_sancion.html'
    success_url = reverse_lazy('eventos:lista_sanciones')

    def form_valid(self, form):
        try:
            cd = form.cleaned_data
            LayerBridge.ejecutar(
                'SancionService',
                'registrar',
                evento_id=cd['evento'].id,
                tipo=cd['tipo'],
                gravedad=cd['gravedad'],
                descripcion=cd['descripcion'],
                encuentro_id=cd['encuentro'].id if cd.get('encuentro') else None,
                participante_id=cd['participante'].id if cd.get('participante') else None,
                equipo_id=cd['equipo'].id if cd.get('equipo') else None,
                fecha_fin_suspension=cd.get('fecha_fin_suspension'),
                resolucion=cd.get('resolucion'),
            )
            messages.success(self.request, 'Sanción / incidencia registrada exitosamente.')
            return redirect(self.success_url)
        except ValidationError as exc:
            messages.error(self.request, _mensaje_error(exc))
            return self.form_invalid(form)


class SancionDetailView(DetailView):
    """Vista de detalle y resolución de sanción"""
    model = SancionIncidencia
    template_name = 'eventos/detalle_sancion.html'
    context_object_name = 'sancion'

    def get_object(self):
        sancion = SancionService.obtener_por_id(self.kwargs.get('pk'))
        if not sancion:
            messages.error(self.request, 'Sanción no encontrada.')
            return None
        return sancion


class SancionDeleteView(ServiceDeleteMixin, DeleteView):
    """Vista para eliminar una sanción"""
    model = SancionIncidencia
    template_name = 'eventos/eliminar_sancion.html'
    success_url = reverse_lazy('eventos:lista_sanciones')
    service_name = 'SancionService'
    success_message = 'Sanción eliminada exitosamente.'

    def _id_param(self) -> str:
        return 'sancion_id'


def cambiar_estado_sancion_view(request, pk):
    """Actualizar estado y resolución de una sanción."""
    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')
        resolucion = request.POST.get('resolucion', '').strip() or None
        try:
            LayerBridge.ejecutar(
                'SancionService',
                'cambiar_estado',
                sancion_id=pk,
                estado=nuevo_estado,
                resolucion=resolucion,
            )
            messages.success(request, f'Estado de sanción actualizado a {nuevo_estado}.')
        except ValidationError as exc:
            messages.error(request, _mensaje_error(exc))
    return redirect('eventos:detalle_sancion', pk=pk)


# ==================== REPORTES, ESTADÍSTICAS Y ARQUITECTURA ====================

def reportes_evento_view(request):
    """Vista de reportes y estadísticas consolidadas del evento."""
    evento_id = request.GET.get('evento')
    evento_int = int(evento_id) if evento_id else None
    try:
        reporte = ReporteService.generar_reporte_evento(evento_int)
    except ValidationError as exc:
        messages.error(request, _mensaje_error(exc))
        reporte = ReporteService.generar_reporte_evento(None)

    context = {
        'reporte': reporte,
        'eventos': EventoService.obtener_todos(),
        'filtro_evento': evento_id or '',
    }
    return render(request, 'eventos/reportes.html', context)


def exportar_reporte_csv_view(request):
    """Exportar tabla de posiciones y métricas del evento a CSV."""
    evento_id = request.GET.get('evento')
    evento_int = int(evento_id) if evento_id else None
    reporte = ReporteService.generar_reporte_evento(evento_int)

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    nombre_archivo = f"reporte_evento_{evento_int or 'general'}.csv"
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'

    writer = csv.writer(response)
    writer.writerow(['Pos', 'Equipo', 'Deporte', 'PJ', 'PG', 'PE', 'PP', 'GF', 'GC', 'DG', 'Puntos'])
    for idx, fila in enumerate(reporte['tabla_posiciones'], start=1):
        writer.writerow([
            idx,
            fila['equipo'].nombre,
            fila['equipo'].deporte.nombre,
            fila['pj'],
            fila['pg'],
            fila['pe'],
            fila['pp'],
            fila['gf'],
            fila['gc'],
            fila['dg'],
            fila['pts'],
        ])

    writer.writerow([])
    writer.writerow(['Métrica', 'Valor'])
    writer.writerow(['Total Encuentros', reporte['resumen_encuentros']['total']])
    writer.writerow(['Encuentros Finalizados', reporte['resumen_encuentros']['finalizados']])
    writer.writerow(['Total Acreditaciones', reporte['acreditaciones']['total']])
    writer.writerow(['Check-ins Realizados', reporte['acreditaciones']['checkin']])
    writer.writerow(['Tasa Asistencia (%)', reporte['acreditaciones']['tasa_asistencia']])
    writer.writerow(['Total Sanciones/Incidencias', reporte['sanciones']['total']])
    return response


def arquitectura_nodos_view(request):
    """Panel en vivo de la arquitectura en 2 capas (2 nodos) y trazas hacia datos."""
    estado_nodos = LayerBridge.verificar_estado_nodos()
    return render(request, 'eventos/arquitectura_nodos.html', {'nodos': estado_nodos})


# ==================== VISTA PRINCIPAL ====================

def home(request):
    """Vista principal del sistema"""
    conteos = ReporteService.obtener_dashboard_global()
    context = {
        **conteos,
        'eventos_futuros': EventoService.obtener_futuros()[:5],
        'proximos_encuentros': EncuentroService.obtener_filtrados(estado='PROGRAMADO')[:5],
    }
    return render(request, 'eventos/home.html', context)
