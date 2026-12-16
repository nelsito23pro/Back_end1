"""
Clases base para el CRUD web de todas las entidades.

Cada entidad (Conductor, Ruta, Viaje, ...) tiene en views.py sus 5 vistas
basadas en clases: ListView, DetailView, CreateView, UpdateView y DeleteView.
Para no repetir la misma lógica 11 veces, esas vistas heredan de las clases
de este archivo, que a su vez heredan de las vistas genéricas nativas de Django.

Así, en views.py cada vista solo declara lo propio de su entidad:
el modelo, el prefijo de sus URL, el formulario y las columnas del listado.
"""
from datetime import date, datetime, time

from django.contrib import messages
from django.contrib.admin.utils import NestedObjects
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import router
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView


# Campos que nunca se muestran en listados ni detalles
CAMPOS_OCULTOS = {'password'}


def valor_para_mostrar(obj, campo):
    """Devuelve el valor de un campo listo para mostrar en una plantilla."""
    if campo.choices:
        # Para campos con opciones mostramos la etiqueta ("En viaje"), no la clave ("VIAJE")
        return getattr(obj, f'get_{campo.name}_display')()
    valor = getattr(obj, campo.name)
    if valor is None or valor == '':
        return '—'
    if isinstance(valor, bool):
        return 'Sí' if valor else 'No'
    if isinstance(valor, datetime):
        return timezone.localtime(valor).strftime('%d-%m-%Y %H:%M')
    if isinstance(valor, date):
        return valor.strftime('%d-%m-%Y')
    if isinstance(valor, time):
        return valor.strftime('%H:%M')
    return str(valor)


class CrudMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """
    Lógica común a las 5 vistas de cada entidad.

    Control de acceso (el orden de los mixins importa):
    1. LoginRequiredMixin: sin sesión iniciada, redirige al login.
    2. PermissionRequiredMixin: con sesión pero sin el permiso, responde 403.

    El permiso se calcula solo, con el formato "aplicacion.accion_modelo".
    Cada vista genérica declara su acción (view, add, change o delete), así
    ConductorListView exige "gestion_transporte.view_conductor" y
    ConductorDeleteView exige "gestion_transporte.delete_conductor".

    - url_base: prefijo de los nombres de URL. Con url_base = 'conductor' se usan
      conductor_lista, conductor_detalle, conductor_crear, conductor_editar
      y conductor_eliminar (definidos en urls.py).
    - solo_lectura: True para entidades que solo se consultan (ver README).
    """
    url_base = ''
    urls = None            # para usar nombres de URL distintos (ej: Vehiculo)
    solo_lectura = False
    accion = 'view'        # cada clase hija indica su acción

    def get_permission_required(self):
        # Si la vista declara permission_required a mano, se respeta
        if self.permission_required:
            return super().get_permission_required()
        meta = self.model._meta
        return (f'{meta.app_label}.{self.accion}_{meta.model_name}',)

    def permisos_usuario(self):
        """Qué acciones puede hacer el usuario sobre este modelo (para las plantillas)."""
        meta = self.model._meta
        usuario = self.request.user
        return {
            accion: usuario.has_perm(f'{meta.app_label}.{accion}_{meta.model_name}')
            for accion in ('view', 'add', 'change', 'delete')
        }

    def get_urls(self):
        if self.urls:
            return self.urls
        b = self.url_base
        return {
            'lista': f'{b}_lista',
            'detalle': f'{b}_detalle',
            'crear': f'{b}_crear',
            'editar': f'{b}_editar',
            'eliminar': f'{b}_eliminar',
        }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        meta = self.model._meta
        context['nombre_singular'] = meta.verbose_name.capitalize()
        context['nombre_plural'] = meta.verbose_name_plural.capitalize()
        context['urls'] = self.get_urls()
        context['solo_lectura'] = self.solo_lectura
        # Las plantillas son genéricas (sirven para cualquier modelo), por eso no
        # pueden escribir {% if perms.gestion_transporte.add_conductor %}:
        # les entregamos el resultado ya calculado en "puede".
        context['puede'] = self.permisos_usuario()
        return context


class CrudListView(CrudMixin, ListView):
    """LISTAR: tabla con las columnas indicadas en campos_lista, paginada."""
    accion = 'view'
    template_name = 'gestion_transporte/crud/lista.html'
    campos_lista = []
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        # Paginar exige un orden fijo; si el modelo no define "ordering", usamos el id
        if not queryset.ordered:
            queryset = queryset.order_by('pk')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        campos = [self.model._meta.get_field(nombre) for nombre in self.campos_lista]
        context['columnas'] = [c.verbose_name.capitalize() for c in campos]
        # object_list ya viene paginado: armamos las filas solo de esta página
        context['filas'] = [
            (obj, [valor_para_mostrar(obj, c) for c in campos])
            for obj in context['object_list']
        ]
        return context


class CrudDetailView(CrudMixin, DetailView):
    """CONSULTAR: muestra todos los campos del registro."""
    accion = 'view'
    template_name = 'gestion_transporte/crud/detalle.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['datos'] = [
            (c.verbose_name.capitalize(), valor_para_mostrar(self.object, c))
            for c in self.model._meta.fields
            if c.name not in CAMPOS_OCULTOS
        ]
        return context


class CrudCreateView(CrudMixin, SuccessMessageMixin, CreateView):
    """CREAR: formulario vacío; al guardar vuelve al listado."""
    accion = 'add'
    template_name = 'gestion_transporte/crud/formulario.html'

    def get_success_url(self):
        return reverse(self.get_urls()['lista'])

    def get_success_message(self, cleaned_data):
        return f'{self.model._meta.verbose_name.capitalize()} "{self.object}" creado correctamente.'


class CrudUpdateView(CrudMixin, SuccessMessageMixin, UpdateView):
    """EDITAR: formulario con los datos actuales; al guardar vuelve al detalle."""
    accion = 'change'
    template_name = 'gestion_transporte/crud/formulario.html'

    def get_success_url(self):
        return reverse(self.get_urls()['detalle'], args=[self.object.pk])

    def get_success_message(self, cleaned_data):
        return f'{self.model._meta.verbose_name.capitalize()} "{self.object}" actualizado.'


class CrudDeleteView(CrudMixin, DeleteView):
    """
    ELIMINAR: GET muestra una página de confirmación y POST borra el registro.

    Antes de borrar revisamos las relaciones:
    - Si otros registros lo usan con on_delete=PROTECT (ej: una Ruta con Viajes),
      no se puede eliminar y se explica por qué.
    - Si hay registros que se borrarían en cascada (CASCADE), se avisan.
    """
    accion = 'delete'
    template_name = 'gestion_transporte/crud/confirmar_eliminar.html'

    def analizar_relaciones(self):
        collector = NestedObjects(using=router.db_for_write(self.model))
        collector.collect([self.object])
        protegidos = {}
        for obj in collector.protected:
            nombre = obj._meta.verbose_name_plural.capitalize()
            protegidos[nombre] = protegidos.get(nombre, 0) + 1
        en_cascada = {
            modelo._meta.verbose_name_plural.capitalize(): len(objetos)
            for modelo, objetos in collector.model_objs.items()
            if modelo is not self.model and objetos
        }
        return protegidos, en_cascada

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['protegidos'], context['en_cascada'] = self.analizar_relaciones()
        return context

    def get_success_url(self):
        return reverse(self.get_urls()['lista'])

    def form_valid(self, form):
        nombre = f'{self.model._meta.verbose_name.capitalize()} "{self.object}"'
        try:
            respuesta = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, f'{nombre} no se puede eliminar porque otros registros dependen de él.')
            return redirect(self.get_urls()['detalle'], pk=self.object.pk)
        messages.success(self.request, f'{nombre} eliminado.')
        return respuesta
