"""
Carga datos de ejemplo en todas las entidades del sistema.

Uso:
    python manage.py cargar_datos_ejemplo

Se puede ejecutar varias veces: los registros que ya existen no se duplican
(se buscan por un campo único con get_or_create).
"""
from datetime import date, datetime, time

from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from gestion_transporte.models import (
    Rol, Usuario, Conductor, Vehiculo, Ruta, Parada,
    EstadoViaje, Viaje, Evento, Incidencia, Auditoria,
)


def momento(fecha, hora):
    """Fecha + hora como datetime con zona horaria (America/Santiago)."""
    return timezone.make_aware(datetime.combine(fecha, hora))


class Command(BaseCommand):
    help = 'Carga datos de ejemplo (conductores, vehículos, rutas, viajes, etc.)'

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Catálogos que ya venían como fixtures en el proyecto
        call_command('loaddata', 'roles', 'estados_viaje', verbosity=0)
        estado = {e.nombre: e for e in EstadoViaje.objects.all()}
        rol = {r.nombre: r for r in Rol.objects.all()}

        # 2. Usuarios del negocio (contraseña encriptada)
        usuarios = {}
        for nombre, apellido, email, rol_nombre in [
            ('Ana', 'Pérez', 'ana.perez@transportes.cl', 'Administrador'),
            ('Carlos', 'Muñoz', 'carlos.munoz@transportes.cl', 'Operador'),
            ('Valeria', 'Torres', 'valeria.torres@transportes.cl', 'Supervisor'),
        ]:
            usuarios[nombre], _ = Usuario.objects.get_or_create(
                email=email,
                defaults={'nombre': nombre, 'apellido': apellido, 'id_rol': rol[rol_nombre],
                          'password': make_password('Clave2026!')},
            )

        # 3. Conductores
        conductores = {}
        for nombre, apellido, rut, licencia, tipo, vence, est in [
            ('Juan', 'Rojas', '12.345.678-5', 'LC-458921', 'A3', date(2028, 3, 15), 'DISPONIBLE'),
            ('María', 'González', '13.456.789-2', 'LC-512347', 'A3', date(2027, 8, 30), 'DISPONIBLE'),
            ('Pedro', 'Soto', '14.567.890-K', 'LC-603158', 'A2', date(2027, 1, 20), 'DISPONIBLE'),
            ('Carolina', 'Fuentes', '15.678.901-7', 'LC-714269', 'A3', date(2029, 5, 10), 'DISPONIBLE'),
            ('Luis', 'Martínez', '16.789.012-3', 'LC-825370', 'A2', date(2026, 12, 20), 'NO_DISPONIBLE'),
            ('Andrea', 'Castillo', '17.890.123-0', 'LC-936481', 'A3', date(2028, 11, 5), 'DISPONIBLE'),
        ]:
            conductores[nombre], _ = Conductor.objects.get_or_create(
                rut=rut,
                defaults={'nombre': nombre, 'apellido': apellido, 'numero_licencia': licencia,
                          'tipo_licencia': tipo, 'fecha_vencimiento_licencia': vence, 'estado': est},
            )

        # 4. Vehículos (uno deshabilitado para mostrar el eliminado lógico)
        vehiculos = {}
        for patente, tipo, marca, modelo, anio, cap, km, est, hab in [
            ('ABCD12', 'Bus', 'Mercedes-Benz', 'O500', 2019, 45, 182450.50, 'DISPONIBLE', True),
            ('FGHJ34', 'Bus', 'Volvo', 'B8R', 2021, 48, 96320.00, 'VIAJE', True),
            ('KLPR56', 'Minibús', 'Hyundai', 'County', 2018, 28, 215780.30, 'MANTENCION', True),
            ('STVW78', 'Furgón', 'Mercedes-Benz', 'Sprinter', 2022, 19, 45210.75, 'DISPONIBLE', True),
            ('XYZB90', 'Bus', 'Scania', 'K310', 2014, 44, 512600.00, 'MANTENCION', False),
        ]:
            vehiculos[patente], _ = Vehiculo.objects.get_or_create(
                patente=patente,
                defaults={'tipo': tipo, 'marca': marca, 'modelo': modelo, 'anio': anio, 'capacidad': cap,
                          'kilometraje': km, 'estado': est, 'habilitado': hab},
            )

        # 5. Rutas con sus paradas
        rutas = {}
        for nombre, origen, destino, km, minutos, est, paradas in [
            ('Temuco - Villarrica', 'Terminal Rodoviario Temuco', 'Terminal Villarrica', 85.5, 70, 'ACTIVA',
             [('Terminal Rodoviario Temuco', 'Av. Vicente Pérez Rosales 01609', time(7, 30)),
              ('Freire', 'Plaza de Freire', time(7, 55)),
              ('Terminal Villarrica', 'Pedro de Valdivia 621', time(8, 40))]),
            ('Temuco - Pucón', 'Terminal Rodoviario Temuco', 'Terminal Pucón', 110.0, 95, 'ACTIVA',
             [('Terminal Rodoviario Temuco', 'Av. Vicente Pérez Rosales 01609', time(9, 0)),
              ('Villarrica', 'Terminal Villarrica', time(10, 10)),
              ('Terminal Pucón', 'Palguín 383', time(10, 35))]),
            ('Temuco - Concepción', 'Terminal Rodoviario Temuco', 'Terminal Collao', 290.0, 240, 'ACTIVA',
             [('Terminal Rodoviario Temuco', 'Av. Vicente Pérez Rosales 01609', time(6, 0)),
              ('Victoria', 'Terminal Victoria', time(6, 50)),
              ('Los Ángeles', 'Terminal Santa María', time(8, 0)),
              ('Terminal Collao', 'Tegualda 860, Concepción', time(10, 0))]),
            ('Temuco - Lautaro', 'Terminal Rodoviario Temuco', 'Plaza de Lautaro', 32.0, 35, 'ACTIVA',
             [('Terminal Rodoviario Temuco', 'Av. Vicente Pérez Rosales 01609', time(12, 0)),
              ('Plaza de Lautaro', 'Calle Bernardo O\'Higgins', time(12, 35))]),
            ('Temuco - Puerto Montt', 'Terminal Rodoviario Temuco', 'Terminal Puerto Montt', 330.0, 300, 'INACTIVA',
             [('Terminal Rodoviario Temuco', 'Av. Vicente Pérez Rosales 01609', time(15, 0)),
              ('Osorno', 'Terminal Osorno', time(18, 0)),
              ('Terminal Puerto Montt', 'Av. Diego Portales 1001', time(20, 0))]),
        ]:
            ruta, creada = Ruta.objects.get_or_create(
                nombre=nombre,
                defaults={'origen': origen, 'destino': destino, 'distancia_km': km,
                          'duracion_estimada': minutos, 'estado': est},
            )
            rutas[nombre] = ruta
            if creada:
                for orden, (p_nombre, ubicacion, hora) in enumerate(paradas, start=1):
                    Parada.objects.create(id_ruta=ruta, nombre=p_nombre, ubicacion=ubicacion,
                                          orden=orden, hora_estimada=hora)

        # 6. Viajes (pasados finalizados, uno en curso y otros programados)
        # (ruta, conductor, vehículo, estado, fecha, salida prog., llegada prog., salida real, llegada real, obs.)
        viajes_def = [
            ('Temuco - Villarrica', 'Juan', 'ABCD12', 'FINALIZADO', date(2026, 12, 1), time(7, 30), time(8, 40),
             time(7, 32), time(8, 45), 'Sin novedades.'),
            ('Temuco - Concepción', 'María', 'FGHJ34', 'FINALIZADO', date(2026, 12, 1), time(6, 0), time(10, 0),
             time(6, 5), time(10, 40), 'Llegada con retraso por pinchazo en ruta 5 Sur.'),
            ('Temuco - Pucón', 'Carolina', 'STVW78', 'FINALIZADO', date(2026, 12, 2), time(9, 0), time(10, 35),
             time(9, 0), time(10, 30), ''),
            ('Temuco - Lautaro', 'Pedro', 'ABCD12', 'CANCELADO', date(2026, 12, 2), time(12, 0), time(12, 35),
             None, None, 'Cancelado por falta de pasajeros.'),
            ('Temuco - Concepción', 'María', 'FGHJ34', 'EN_CURSO', date(2026, 12, 3), time(6, 0), time(10, 0),
             time(6, 10), None, ''),
            ('Temuco - Villarrica', 'Andrea', 'STVW78', 'ASIGNADO', date(2026, 12, 4), time(7, 30), time(8, 40),
             None, None, ''),
            ('Temuco - Pucón', 'Juan', 'ABCD12', 'PROGRAMADO', date(2026, 12, 5), time(9, 0), time(10, 35),
             None, None, 'Viaje de fin de semana, alta demanda.'),
            ('Temuco - Lautaro', 'Carolina', 'STVW78', 'PROGRAMADO', date(2026, 12, 6), time(12, 0), time(12, 35),
             None, None, ''),
        ]
        viajes_nuevos = []
        for r, c, v, e, fecha, sp, lp, sr, lr, obs in viajes_def:
            viaje, creado = Viaje.objects.get_or_create(
                id_ruta=rutas[r], fecha_viaje=fecha, hora_salida_programada=sp,
                defaults={'id_conductor': conductores[c], 'id_vehiculo': vehiculos[v], 'id_estado': estado[e],
                          'hora_llegada_programada': lp, 'hora_salida_real': sr, 'hora_llegada_real': lr,
                          'observaciones': obs},
            )
            if creado:
                viajes_nuevos.append(viaje)

        # 7. Eventos e incidencias (solo para los viajes recién creados)
        ana, carlos, valeria = usuarios['Ana'], usuarios['Carlos'], usuarios['Valeria']
        for viaje in viajes_nuevos:
            nombre_estado = viaje.id_estado.nombre
            if viaje.hora_salida_real:
                self.evento(viaje, carlos, 'SALIDA', 'Bus sale del terminal.', 'ASIGNADO', 'EN_CURSO',
                            viaje.hora_salida_real)
            if viaje.hora_llegada_real:
                self.evento(viaje, carlos, 'LLEGADA', 'Bus llega a destino.', 'EN_CURSO', 'FINALIZADO',
                            viaje.hora_llegada_real)
            if nombre_estado == 'CANCELADO':
                self.evento(viaje, valeria, 'CANCELACION', 'Se cancela por baja demanda.', 'PROGRAMADO',
                            'CANCELADO', time(10, 0))
            if nombre_estado == 'ASIGNADO':
                self.evento(viaje, ana, 'ASIGNACION', 'Se asigna conductor y vehículo.', 'PROGRAMADO',
                            'ASIGNADO', time(17, 0), dia=date(2026, 12, 3))

            if viaje.id_ruta.nombre == 'Temuco - Concepción' and nombre_estado == 'FINALIZADO':
                self.incidencia(viaje, carlos, 'Pinchazo', 'Pinchazo en neumático trasero, km 520 de la Ruta 5 Sur.',
                                'MEDIA', 'CERRADA', time(7, 40))
            if viaje.id_ruta.nombre == 'Temuco - Concepción' and nombre_estado == 'EN_CURSO':
                self.incidencia(viaje, carlos, 'Retraso', 'Congestión en la salida norte de Temuco.',
                                'BAJA', 'ABIERTA', time(6, 30))
            if viaje.id_ruta.nombre == 'Temuco - Pucón' and nombre_estado == 'FINALIZADO':
                self.incidencia(viaje, valeria, 'Falla mecánica', 'Luz de advertencia de frenos encendida; '
                                'se envía el furgón a revisión.', 'ALTA', 'EN_REVISION', time(10, 45))

        # 8. Bitácora de auditoría (solo lectura en el CRUD web)
        if viajes_nuevos:
            for usuario, tabla, registro, accion, detalle, dia, hora in [
                (ana, 'usuario', None, 'LOGIN', 'Inicio de sesión exitoso.', date(2026, 12, 1), time(5, 45)),
                (ana, 'viaje', viajes_nuevos[0].pk, 'INSERT', 'Se programa viaje Temuco - Villarrica.',
                 date(2026, 11, 28), time(16, 20)),
                (carlos, 'viaje', viajes_nuevos[1].pk, 'UPDATE', 'Estado EN_CURSO -> FINALIZADO.',
                 date(2026, 12, 1), time(10, 41)),
                (valeria, 'viaje', viajes_nuevos[3].pk, 'UPDATE', 'Estado PROGRAMADO -> CANCELADO.',
                 date(2026, 12, 2), time(10, 0)),
                (ana, 'vehiculo', vehiculos['XYZB90'].pk, 'UPDATE', 'Vehículo deshabilitado (fin de vida útil).',
                 date(2026, 12, 2), time(15, 30)),
                (valeria, 'incidencia', None, 'INSERT', 'Se registra falla mecánica en viaje a Pucón.',
                 date(2026, 12, 2), time(10, 45)),
                (carlos, 'usuario', None, 'LOGIN', 'Inicio de sesión exitoso.', date(2026, 12, 3), time(5, 50)),
            ]:
                a = Auditoria.objects.create(id_usuario=usuario, tabla_afectada=tabla, id_registro=registro,
                                             accion=accion, detalle=detalle)
                # fecha_hora es auto_now_add: la ajustamos después para que sea realista
                Auditoria.objects.filter(pk=a.pk).update(fecha_hora=momento(dia, hora))

        # Resumen
        for modelo in [Rol, Usuario, Conductor, Vehiculo, Ruta, Parada, EstadoViaje,
                       Viaje, Evento, Incidencia, Auditoria]:
            self.stdout.write(f'  {modelo._meta.verbose_name_plural:<18} {modelo.objects.count()}')
        self.stdout.write(self.style.SUCCESS('Datos de ejemplo cargados.'))

    def evento(self, viaje, usuario, tipo, descripcion, anterior, nuevo, hora, dia=None):
        e = Evento.objects.create(id_viaje=viaje, id_usuario=usuario, tipo_evento=tipo, descripcion=descripcion,
                                  estado_anterior=anterior, estado_nuevo=nuevo)
        Evento.objects.filter(pk=e.pk).update(fecha_hora=momento(dia or viaje.fecha_viaje, hora))

    def incidencia(self, viaje, usuario, tipo, descripcion, gravedad, estado, hora):
        i = Incidencia.objects.create(id_viaje=viaje, id_usuario=usuario, tipo=tipo, descripcion=descripcion,
                                      gravedad=gravedad, estado=estado)
        Incidencia.objects.filter(pk=i.pk).update(fecha_hora=momento(viaje.fecha_viaje, hora))
