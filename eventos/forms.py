from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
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


def _strip_required(valor: str, mensaje: str) -> str:
    """Limpiar espacios y validar que el campo no esté vacío."""
    if valor:
        valor = valor.strip()
        if not valor:
            raise ValidationError(mensaje)
    return valor


class DeporteForm(forms.ModelForm):
    """Formulario para crear y editar Deportes"""

    class Meta:
        model = Deporte
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del deporte'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del deporte (opcional)'
            })
        }
        labels = {
            'nombre': 'Nombre del Deporte',
            'descripcion': 'Descripción'
        }

    def clean_nombre(self):
        return _strip_required(self.cleaned_data.get('nombre'), "El nombre no puede estar vacío")


class SedeForm(forms.ModelForm):
    """Formulario para crear y editar Sedes / Escenarios deportivos"""

    class Meta:
        model = Sede
        fields = ['nombre', 'tipo', 'direccion', 'ciudad', 'capacidad', 'disponible', 'observaciones']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Estadio Olímpico Atahualpa'
            }),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese la dirección exacta'
            }),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese la ciudad'
            }),
            'capacidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'disponible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Observaciones de infraestructura o accesibilidad (opcional)'
            }),
        }

    def clean_nombre(self):
        return _strip_required(self.cleaned_data.get('nombre'), "El nombre de la sede no puede estar vacío")

    def clean_direccion(self):
        return _strip_required(self.cleaned_data.get('direccion'), "La dirección no puede estar vacía")

    def clean_ciudad(self):
        return _strip_required(self.cleaned_data.get('ciudad'), "La ciudad no puede estar vacía")


class EquipoForm(forms.ModelForm):
    """Formulario para crear y editar Equipos / Clubes deportivos"""

    class Meta:
        model = Equipo
        fields = ['nombre', 'sigla', 'deporte', 'ciudad', 'entrenador', 'fecha_fundacion', 'estado']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre del equipo o club'
            }),
            'sigla': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. LDU, BSC, IDV (opcional)'
            }),
            'deporte': forms.Select(attrs={'class': 'form-select'}),
            'ciudad': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese la ciudad'
            }),
            'entrenador': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del entrenador / DT (opcional)'
            }),
            'fecha_fundacion': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'nombre': 'Nombre del Equipo / Club',
            'sigla': 'Sigla / Código',
            'deporte': 'Deporte',
            'ciudad': 'Ciudad',
            'entrenador': 'Director Técnico / Entrenador',
            'fecha_fundacion': 'Fecha de Fundación',
            'estado': 'Estado',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')

    def clean_nombre(self):
        return _strip_required(self.cleaned_data.get('nombre'), "El nombre no puede estar vacío")

    def clean_ciudad(self):
        return _strip_required(self.cleaned_data.get('ciudad'), "La ciudad no puede estar vacía")


class ParticipanteForm(forms.ModelForm):
    """Formulario para crear y editar Participantes"""

    class Meta:
        model = Participante
        fields = ['nombre', 'apellido', 'email', 'telefono', 'equipo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el apellido'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el teléfono (opcional)'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'email': 'Email',
            'telefono': 'Teléfono',
            'equipo': 'Equipo / Club (opcional)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['equipo'].queryset = Equipo.objects.select_related('deporte').order_by('nombre')
        self.fields['equipo'].required = False

    def clean_nombre(self):
        return _strip_required(self.cleaned_data.get('nombre'), "El nombre no puede estar vacío")

    def clean_apellido(self):
        return _strip_required(self.cleaned_data.get('apellido'), "El apellido no puede estar vacío")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.strip().lower()
        return email


class EventoForm(forms.ModelForm):
    """Formulario para crear y editar Eventos"""

    class Meta:
        model = Evento
        fields = ['nombre', 'deporte', 'sede', 'fecha', 'lugar', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el nombre del evento'}),
            'deporte': forms.Select(attrs={'class': 'form-select'}),
            'sede': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'lugar': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el lugar del evento'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ingrese una descripción del evento (opcional)'
            }),
        }
        labels = {
            'nombre': 'Nombre del Evento',
            'deporte': 'Deporte',
            'sede': 'Sede Principal (opcional)',
            'fecha': 'Fecha y Hora',
            'lugar': 'Lugar',
            'descripcion': 'Descripción',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['deporte'].queryset = Deporte.objects.all().order_by('nombre')
        self.fields['sede'].queryset = Sede.objects.all().order_by('nombre')
        self.fields['sede'].required = False

    def clean_nombre(self):
        return _strip_required(self.cleaned_data.get('nombre'), "El nombre no puede estar vacío")

    def clean_lugar(self):
        return _strip_required(self.cleaned_data.get('lugar'), "El lugar no puede estar vacío")

    def clean_fecha(self):
        fecha = self.cleaned_data.get('fecha')
        if fecha and fecha < timezone.now():
            raise ValidationError("No se pueden crear eventos en el pasado")
        return fecha


class EncuentroForm(forms.ModelForm):
    """Formulario para programar y actualizar Encuentros en el calendario"""

    class Meta:
        model = Encuentro
        fields = [
            'evento',
            'sede',
            'equipo_local',
            'equipo_visitante',
            'fecha_hora',
            'duracion_minutos',
            'jornada',
            'estado',
            'marcador_local',
            'marcador_visitante',
            'observaciones',
        ]
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'sede': forms.Select(attrs={'class': 'form-select'}),
            'equipo_local': forms.Select(attrs={'class': 'form-select'}),
            'equipo_visitante': forms.Select(attrs={'class': 'form-select'}),
            'fecha_hora': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'duracion_minutos': forms.NumberInput(attrs={'class': 'form-control', 'min': 15}),
            'jornada': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Jornada 1, Semifinal'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'marcador_local': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'marcador_visitante': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['evento'].queryset = Evento.objects.select_related('deporte').order_by('-fecha')
        self.fields['sede'].queryset = Sede.objects.order_by('nombre')
        self.fields['equipo_local'].queryset = Equipo.objects.select_related('deporte').order_by('nombre')
        self.fields['equipo_visitante'].queryset = Equipo.objects.select_related('deporte').order_by('nombre')
        if not self.instance.pk:
            self.fields['estado'].initial = 'PROGRAMADO'
            self.fields['marcador_local'].initial = 0
            self.fields['marcador_visitante'].initial = 0


class AcreditacionForm(forms.ModelForm):
    """Formulario para emitir Acreditaciones y preparar Check-in"""

    class Meta:
        model = AcreditacionCheckIn
        fields = ['evento', 'participante', 'equipo', 'encuentro', 'rol', 'codigo_acreditacion', 'observaciones']
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'participante': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'encuentro': forms.Select(attrs={'class': 'form-select'}),
            'rol': forms.Select(attrs={'class': 'form-select'}),
            'codigo_acreditacion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dejar vacío para generar código automático'
            }),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['evento'].queryset = Evento.objects.order_by('-fecha')
        self.fields['participante'].queryset = Participante.objects.order_by('apellido', 'nombre')
        self.fields['equipo'].queryset = Equipo.objects.order_by('nombre')
        self.fields['encuentro'].queryset = Encuentro.objects.select_related(
            'equipo_local', 'equipo_visitante'
        ).order_by('fecha_hora')
        self.fields['equipo'].required = False
        self.fields['encuentro'].required = False
        self.fields['codigo_acreditacion'].required = False


class SancionForm(forms.ModelForm):
    """Formulario para registrar Sanciones e Incidencias"""

    class Meta:
        model = SancionIncidencia
        fields = [
            'evento',
            'encuentro',
            'participante',
            'equipo',
            'tipo',
            'gravedad',
            'descripcion',
            'fecha_fin_suspension',
            'resolucion',
        ]
        widgets = {
            'evento': forms.Select(attrs={'class': 'form-select'}),
            'encuentro': forms.Select(attrs={'class': 'form-select'}),
            'participante': forms.Select(attrs={'class': 'form-select'}),
            'equipo': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'gravedad': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Detalle los hechos ocurridos y la causal disciplinaria'
            }),
            'fecha_fin_suspension': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'resolucion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['evento'].queryset = Evento.objects.order_by('-fecha')
        self.fields['encuentro'].queryset = Encuentro.objects.select_related(
            'equipo_local', 'equipo_visitante'
        ).order_by('-fecha_hora')
        self.fields['participante'].queryset = Participante.objects.order_by('apellido', 'nombre')
        self.fields['equipo'].queryset = Equipo.objects.order_by('nombre')
        self.fields['encuentro'].required = False
        self.fields['participante'].required = False
        self.fields['equipo'].required = False
        self.fields['fecha_fin_suspension'].required = False
