"""
Crea (o actualiza) los grupos de ejemplo con sus permisos:

    python manage.py crear_grupos

- Operadores: trabajo diario. Consultan todo; crean y modifican viajes,
  eventos, incidencias, vehículos, conductores, rutas y paradas. No eliminan.
- Supervisores: todo lo de Operadores, más eliminar, más administrar la
  configuración (roles, usuarios del negocio, estados de viaje) y ver los grupos.

Auditoría es de solo lectura para ambos (solo el permiso "view").
Se puede ejecutar varias veces: deja los grupos siempre con estos permisos.
Para agregar usuarios a los grupos: /grupos/ o el panel /admin/.
"""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction

APP = 'gestion_transporte'

# Modelos de la operación diaria
OPERACION = ['viaje', 'evento', 'incidencia', 'vehiculo', 'conductor', 'ruta', 'parada']
# Modelos de configuración: los operadores solo los consultan
CONFIGURACION = ['rol', 'usuario', 'estadoviaje']
# Solo lectura para todos
LECTURA = ['auditoria']


def permisos(app, acciones, modelos):
    codigos = [f'{accion}_{modelo}' for accion in acciones for modelo in modelos]
    encontrados = list(Permission.objects.filter(content_type__app_label=app, codename__in=codigos))
    faltan = set(codigos) - {p.codename for p in encontrados}
    if faltan:
        raise SystemExit(f'Faltan permisos {sorted(faltan)}: ejecuta primero "python manage.py migrate".')
    return encontrados


GRUPOS = {
    'Operadores': lambda: (
        permisos(APP, ['view'], OPERACION + CONFIGURACION + LECTURA)
        + permisos(APP, ['add', 'change'], OPERACION)
    ),
    'Supervisores': lambda: (
        permisos(APP, ['view', 'add', 'change', 'delete'], OPERACION + CONFIGURACION)
        + permisos(APP, ['view'], LECTURA)
        + permisos('auth', ['view'], ['group'])
    ),
}


class Command(BaseCommand):
    help = 'Crea los grupos Operadores y Supervisores con sus permisos.'

    @transaction.atomic
    def handle(self, *args, **options):
        for nombre, obtener_permisos in GRUPOS.items():
            # name__iexact: reutiliza un grupo existente aunque esté en minúsculas
            grupo = Group.objects.filter(name__iexact=nombre).first()
            accion = 'actualizado'
            if grupo is None:
                grupo = Group(name=nombre)
                accion = 'creado'
            grupo.name = nombre
            grupo.save()
            lista = obtener_permisos()
            grupo.permissions.set(lista)
            usuarios = ', '.join(grupo.user_set.values_list('username', flat=True)) or 'ninguno'
            self.stdout.write(self.style.SUCCESS(
                f'Grupo "{nombre}" {accion}: {len(lista)} permisos. Usuarios: {usuarios}.'
            ))
