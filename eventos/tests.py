from datetime import date, timedelta
import json
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Deporte, Equipo, Evento, Participante, Sede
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


class NCapasModulosTestCase(TestCase):
    """Pruebas unitarias e integración para todos los módulos N-Capas"""

    def setUp(self):
        self.client = Client()
        self.futbol = DeporteService.crear("Fútbol", "Balompié")
        self.basket = DeporteService.crear("Baloncesto", "Cancha cubierta")
        self.sede = SedeService.crear(
            nombre="Estadio Central",
            tipo="ESTADIO",
            direccion="Av. Principal 100",
            ciudad="Quito",
            capacidad=25000,
        )
        self.equipo_a = EquipoService.crear(
            nombre="Leones FC",
            deporte_id=self.futbol.id,
            ciudad="Quito",
            sigla="LFC",
            entrenador="DT Uno",
            fecha_fundacion=date(2015, 1, 10),
        )
        self.equipo_b = EquipoService.crear(
            nombre="Tigres SC",
            deporte_id=self.futbol.id,
            ciudad="Guayaquil",
            sigla="TSC",
        )
        self.equipo_basket = EquipoService.crear(
            nombre="Halcones",
            deporte_id=self.basket.id,
            ciudad="Cuenca",
        )
        self.participante = ParticipanteService.crear(
            nombre="Carlos",
            apellido="Ruiz",
            email="carlos@example.com",
            equipo_id=self.equipo_a.id,
        )
        self.evento = EventoService.crear(
            nombre="Torneo Apertura",
            deporte_id=self.futbol.id,
            fecha=timezone.now() + timedelta(days=5),
            lugar="Quito",
            sede_id=self.sede.id,
        )

    def test_equipo_reglas_negocio(self):
        with self.assertRaises(ValidationError):
            EquipoService.crear("Leones FC", self.futbol.id, "Quito")
        with self.assertRaises(ValidationError):
            EquipoService.crear("Equipo Futuro", self.futbol.id, "Quito", fecha_fundacion=date(2099, 1, 1))
        equipos = EquipoService.obtener_por_deporte(self.futbol.id)
        self.assertEqual(equipos.count(), 2)

    def test_sede_reglas_negocio(self):
        with self.assertRaises(ValidationError):
            SedeService.crear("Estadio Central", "ESTADIO", "Dir", "Quito", capacidad=500)
        with self.assertRaises(ValidationError):
            SedeService.crear("Mini Cancha", "CANCHA", "Dir", "Quito", capacidad=0)

    def test_encuentro_programacion_y_conflicto_sede(self):
        inicio = timezone.now() + timedelta(days=6)
        encuentro = EncuentroService.programar(
            evento_id=self.evento.id,
            sede_id=self.sede.id,
            equipo_local_id=self.equipo_a.id,
            equipo_visitante_id=self.equipo_b.id,
            fecha_hora=inicio,
            duracion_minutos=90,
            jornada="Fecha 1",
        )
        self.assertEqual(encuentro.estado, "PROGRAMADO")

        # Solapamiento de horario en la misma sede debe fallar
        with self.assertRaises(ValidationError):
            EncuentroService.programar(
                evento_id=self.evento.id,
                sede_id=self.sede.id,
                equipo_local_id=self.equipo_b.id,
                equipo_visitante_id=self.equipo_a.id,
                fecha_hora=inicio + timedelta(minutes=30),
                duracion_minutos=90,
            )

        # Equipo de otro deporte debe fallar
        with self.assertRaises(ValidationError):
            EncuentroService.programar(
                evento_id=self.evento.id,
                sede_id=self.sede.id,
                equipo_local_id=self.equipo_a.id,
                equipo_visitante_id=self.equipo_basket.id,
                fecha_hora=inicio + timedelta(hours=4),
            )

        # No se puede eliminar sede ni equipo con encuentros asociados
        with self.assertRaises(ValidationError):
            SedeService.eliminar(self.sede.id)
        with self.assertRaises(ValidationError):
            EquipoService.eliminar(self.equipo_a.id)

    def test_acreditacion_checkin_y_bloqueo_por_sancion(self):
        acred = AcreditacionService.acreditar(
            evento_id=self.evento.id,
            participante_id=self.participante.id,
            rol="DEPORTISTA",
        )
        self.assertTrue(acred.codigo_acreditacion.startswith("ACR-"))

        # Sanción de suspensión bloquea el check-in
        sancion = SancionService.registrar(
            evento_id=self.evento.id,
            tipo="SUSPENSION",
            gravedad="GRAVE",
            descripcion="Falta grave al reglamento",
            participante_id=self.participante.id,
        )
        with self.assertRaises(ValidationError):
            AcreditacionService.realizar_checkin(acred.id)

        # Al cumplir sanción, el check-in procede
        SancionService.cambiar_estado(sancion.id, "CUMPLIDA", "Cumplida fecha de suspensión")
        acred_actualizada = AcreditacionService.realizar_checkin(acred.id)
        self.assertEqual(acred_actualizada.estado, "CHECK_IN")
        self.assertIsNotNone(acred_actualizada.fecha_checkin)

    def test_sancion_equipo_y_reportes_estadisticos(self):
        inicio = timezone.now() + timedelta(days=7)
        enc = EncuentroService.programar(
            evento_id=self.evento.id,
            sede_id=self.sede.id,
            equipo_local_id=self.equipo_a.id,
            equipo_visitante_id=self.equipo_b.id,
            fecha_hora=inicio,
        )
        EncuentroService.actualizar(
            enc.id,
            estado="FINALIZADO",
            marcador_local=2,
            marcador_visitante=0,
        )

        # Sancionar equipo B lo pasa a SUSPENDIDO y luego anular lo reactiva
        sancion_eq = SancionService.registrar(
            evento_id=self.evento.id,
            tipo="SUSPENSION",
            gravedad="MUY_GRAVE",
            descripcion="Incumplimiento administrativo",
            equipo_id=self.equipo_b.id,
        )
        self.assertEqual(Equipo.objects.get(pk=self.equipo_b.id).estado, "SUSPENDIDO")
        SancionService.cambiar_estado(sancion_eq.id, "ANULADA", "Apelación aceptada")
        self.assertEqual(Equipo.objects.get(pk=self.equipo_b.id).estado, "ACTIVO")

        reporte = ReporteService.generar_reporte_evento(self.evento.id)
        self.assertEqual(reporte["resumen_encuentros"]["finalizados"], 1)
        self.assertEqual(reporte["tabla_posiciones"][0]["equipo"].id, self.equipo_a.id)
        self.assertEqual(reporte["tabla_posiciones"][0]["pts"], 3)

    def test_vistas_y_api_nodo_negocio(self):
        # Vistas principales responden 200
        for url_name in [
            'eventos:home',
            'eventos:lista_sedes',
            'eventos:lista_equipos',
            'eventos:lista_encuentros',
            'eventos:lista_acreditaciones',
            'eventos:lista_sanciones',
            'eventos:reportes_evento',
            'eventos:exportar_reporte_csv',
            'eventos:arquitectura_nodos',
        ]:
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f"Falló {url_name}")

        # Health de arquitectura 2 capas y dispatch de operaciones
        health = self.client.get(reverse('eventos:api_capas_health'))
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()['architecture'], '2-capas')
        self.assertEqual(health.json()['db_status'], 'OK')

        health_legacy = self.client.get(reverse('eventos:api_negocio_health'))
        self.assertEqual(health_legacy.status_code, 200)
        self.assertEqual(health_legacy.json()['db_status'], 'OK')

        dispatch = self.client.post(
            reverse('eventos:api_negocio_dispatch'),
            data=json.dumps({
                'service': 'EquipoService',
                'method': 'crear',
                'payload': {
                    'nombre': 'Cóndores FC',
                    'deporte_id': self.futbol.id,
                    'ciudad': 'Ambato',
                    'sigla': 'CFC',
                },
            }),
            content_type='application/json',
        )
        self.assertEqual(dispatch.status_code, 200)
        self.assertTrue(Equipo.objects.filter(nombre='Cóndores FC').exists())

        # Verificar que DeleteView respeta DeporteService.eliminar (bloquea borrar deporte con eventos)
        resp_del = self.client.post(reverse('eventos:eliminar_deporte', kwargs={'pk': self.futbol.id}))
        self.assertEqual(resp_del.status_code, 302)
        self.assertTrue(Deporte.objects.filter(pk=self.futbol.id).exists())
