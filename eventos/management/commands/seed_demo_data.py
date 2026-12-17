from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from eventos.models import (
    AcreditacionCheckIn,
    Deporte,
    Encuentro,
    Equipo,
    Evento,
    Participante,
    SancionIncidencia,
    Sede,
)


class Command(BaseCommand):
    help = "Carga datos de demostración para todos los módulos del sistema N-Capas"

    def handle(self, *args, **options):
        futbol, _ = Deporte.objects.get_or_create(
            nombre="Fútbol",
            defaults={"descripcion": "Fútbol profesional y amateur 11 vs 11"}
        )
        basket, _ = Deporte.objects.get_or_create(
            nombre="Baloncesto",
            defaults={"descripcion": "Baloncesto en coliseo cubierto"}
        )

        estadio, _ = Sede.objects.get_or_create(
            nombre="Estadio Olímpico Central",
            defaults={
                "tipo": "ESTADIO",
                "direccion": "Av. 6 de Diciembre y Naciones Unidas",
                "ciudad": "Quito",
                "capacidad": 35000,
                "disponible": True,
            }
        )
        coliseo, _ = Sede.objects.get_or_create(
            nombre="Coliseo General Rumiñahui",
            defaults={
                "tipo": "COLISEO",
                "direccion": "Av. Ladrón de Guevara",
                "ciudad": "Quito",
                "capacidad": 12000,
                "disponible": True,
            }
        )

        eq_leones, _ = Equipo.objects.get_or_create(
            nombre="Club Leones FC",
            defaults={
                "sigla": "LFC",
                "deporte": futbol,
                "ciudad": "Quito",
                "entrenador": "Carlos Méndez",
                "fecha_fundacion": date(2015, 5, 10),
                "estado": "ACTIVO",
            }
        )
        eq_aguilas, _ = Equipo.objects.get_or_create(
            nombre="Águilas del Sur",
            defaults={
                "sigla": "AGU",
                "deporte": futbol,
                "ciudad": "Cuenca",
                "entrenador": "Luis Torres",
                "fecha_fundacion": date(2018, 8, 20),
                "estado": "ACTIVO",
            }
        )
        eq_titanes, _ = Equipo.objects.get_or_create(
            nombre="Titanes Basket",
            defaults={
                "sigla": "TIT",
                "deporte": basket,
                "ciudad": "Guayaquil",
                "entrenador": "Ana Salazar",
                "fecha_fundacion": date(2020, 2, 14),
                "estado": "ACTIVO",
            }
        )

        p1, _ = Participante.objects.get_or_create(
            email="juan.perez@deportes.ec",
            defaults={
                "nombre": "Juan",
                "apellido": "Pérez",
                "telefono": "0991112233",
                "equipo": eq_leones,
            }
        )
        p2, _ = Participante.objects.get_or_create(
            email="maria.gomez@deportes.ec",
            defaults={
                "nombre": "María",
                "apellido": "Gómez",
                "telefono": "0994445566",
                "equipo": eq_aguilas,
            }
        )

        ahora = timezone.now()
        copa, _ = Evento.objects.get_or_create(
            nombre="Copa Nacional Interclubes 2026",
            defaults={
                "deporte": futbol,
                "sede": estadio,
                "fecha": ahora + timedelta(days=7),
                "lugar": "Quito - Estadio Olímpico Central",
                "descripcion": "Torneo nacional oficial con fase de grupos y eliminación directa.",
            }
        )

        enc1, _ = Encuentro.objects.get_or_create(
            evento=copa,
            sede=estadio,
            equipo_local=eq_leones,
            equipo_visitante=eq_aguilas,
            jornada="Jornada 1",
            defaults={
                "fecha_hora": ahora + timedelta(days=8, hours=15),
                "duracion_minutos": 90,
                "estado": "FINALIZADO",
                "marcador_local": 3,
                "marcador_visitante": 1,
            }
        )

        AcreditacionCheckIn.objects.get_or_create(
            codigo_acreditacion="ACR-DEMO-001",
            defaults={
                "evento": copa,
                "participante": p1,
                "equipo": eq_leones,
                "encuentro": enc1,
                "rol": "DEPORTISTA",
                "estado": "CHECK_IN",
                "fecha_checkin": ahora,
            }
        )
        AcreditacionCheckIn.objects.get_or_create(
            codigo_acreditacion="ACR-DEMO-002",
            defaults={
                "evento": copa,
                "participante": p2,
                "equipo": eq_aguilas,
                "encuentro": enc1,
                "rol": "DEPORTISTA",
                "estado": "ACREDITADO",
            }
        )

        SancionIncidencia.objects.get_or_create(
            evento=copa,
            encuentro=enc1,
            participante=p2,
            tipo="TARJETA_AMARILLA",
            defaults={
                "equipo": eq_aguilas,
                "gravedad": "LEVE",
                "descripcion": "Amonestación por juego brusco al minuto 64.",
                "estado": "ACTIVA",
            }
        )

        self.stdout.write(self.style.SUCCESS(
            f"Datos de demostración listos ({eq_titanes.nombre}, {coliseo.nombre}, etc.)."
        ))
