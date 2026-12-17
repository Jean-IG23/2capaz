from django.urls import path
from . import api_negocio, views

app_name = 'eventos'

urlpatterns = [
    # Home y Arquitectura 2 Capas (2 Nodos)
    path('', views.home, name='home'),
    path('arquitectura-nodos/', views.arquitectura_nodos_view, name='arquitectura_nodos'),

    # API de Estado y Operaciones entre Capas
    path('api/capas/health/', api_negocio.health_negocio, name='api_capas_health'),
    path('api/negocio/health/', api_negocio.health_negocio, name='api_negocio_health'),
    path('api/negocio/dispatch/', api_negocio.dispatch_negocio, name='api_negocio_dispatch'),
    path('api/negocio/reporte/', api_negocio.reporte_negocio, name='api_negocio_reporte'),

    # Deportes
    path('deportes/', views.DeporteListView.as_view(), name='lista_deportes'),
    path('deportes/crear/', views.DeporteCreateView.as_view(), name='crear_deporte'),
    path('deportes/<int:pk>/', views.DeporteDetailView.as_view(), name='detalle_deporte'),
    path('deportes/<int:pk>/editar/', views.DeporteUpdateView.as_view(), name='editar_deporte'),
    path('deportes/<int:pk>/eliminar/', views.DeporteDeleteView.as_view(), name='eliminar_deporte'),

    # Sedes / Escenarios deportivos
    path('sedes/', views.SedeListView.as_view(), name='lista_sedes'),
    path('sedes/crear/', views.SedeCreateView.as_view(), name='crear_sede'),
    path('sedes/<int:pk>/', views.SedeDetailView.as_view(), name='detalle_sede'),
    path('sedes/<int:pk>/editar/', views.SedeUpdateView.as_view(), name='editar_sede'),
    path('sedes/<int:pk>/eliminar/', views.SedeDeleteView.as_view(), name='eliminar_sede'),

    # Equipos / Clubes
    path('equipos/', views.EquipoListView.as_view(), name='lista_equipos'),
    path('equipos/crear/', views.EquipoCreateView.as_view(), name='crear_equipo'),
    path('equipos/<int:pk>/', views.EquipoDetailView.as_view(), name='detalle_equipo'),
    path('equipos/<int:pk>/editar/', views.EquipoUpdateView.as_view(), name='editar_equipo'),
    path('equipos/<int:pk>/eliminar/', views.EquipoDeleteView.as_view(), name='eliminar_equipo'),

    # Participantes
    path('participantes/', views.ParticipanteListView.as_view(), name='lista_participantes'),
    path('participantes/crear/', views.ParticipanteCreateView.as_view(), name='crear_participante'),
    path('participantes/<int:pk>/', views.ParticipanteDetailView.as_view(), name='detalle_participante'),
    path('participantes/<int:pk>/editar/', views.ParticipanteUpdateView.as_view(), name='editar_participante'),
    path('participantes/<int:pk>/eliminar/', views.ParticipanteDeleteView.as_view(), name='eliminar_participante'),

    # Eventos
    path('eventos/', views.EventoListView.as_view(), name='lista_eventos'),
    path('eventos/crear/', views.EventoCreateView.as_view(), name='crear_evento'),
    path('eventos/<int:pk>/', views.EventoDetailView.as_view(), name='detalle_evento'),
    path('eventos/<int:pk>/editar/', views.EventoUpdateView.as_view(), name='editar_evento'),
    path('eventos/<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='eliminar_evento'),
    path('eventos/<int:pk>/inscribir/', views.evento_inscribir_participante, name='inscribir_participante'),

    # Calendario y Programación de Encuentros
    path('encuentros/', views.EncuentroListView.as_view(), name='lista_encuentros'),
    path('encuentros/crear/', views.EncuentroCreateView.as_view(), name='crear_encuentro'),
    path('encuentros/<int:pk>/', views.EncuentroDetailView.as_view(), name='detalle_encuentro'),
    path('encuentros/<int:pk>/editar/', views.EncuentroUpdateView.as_view(), name='editar_encuentro'),
    path('encuentros/<int:pk>/eliminar/', views.EncuentroDeleteView.as_view(), name='eliminar_encuentro'),

    # Control de Asistencia y Acreditación (Check-in)
    path('acreditaciones/', views.AcreditacionListView.as_view(), name='lista_acreditaciones'),
    path('acreditaciones/crear/', views.AcreditacionCreateView.as_view(), name='crear_acreditacion'),
    path('acreditaciones/<int:pk>/checkin/', views.realizar_checkin_view, name='realizar_checkin'),
    path('acreditaciones/<int:pk>/ausente/', views.marcar_ausente_view, name='marcar_ausente'),
    path('acreditaciones/<int:pk>/eliminar/', views.AcreditacionDeleteView.as_view(), name='eliminar_acreditacion'),

    # Gestión de Sanciones e Incidencias
    path('sanciones/', views.SancionListView.as_view(), name='lista_sanciones'),
    path('sanciones/crear/', views.SancionCreateView.as_view(), name='crear_sancion'),
    path('sanciones/<int:pk>/', views.SancionDetailView.as_view(), name='detalle_sancion'),
    path('sanciones/<int:pk>/estado/', views.cambiar_estado_sancion_view, name='cambiar_estado_sancion'),
    path('sanciones/<int:pk>/eliminar/', views.SancionDeleteView.as_view(), name='eliminar_sancion'),

    # Reportes y Estadísticas
    path('reportes/', views.reportes_evento_view, name='reportes_evento'),
    path('reportes/exportar-csv/', views.exportar_reporte_csv_view, name='exportar_reporte_csv'),
]
