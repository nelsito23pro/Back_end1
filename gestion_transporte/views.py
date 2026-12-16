from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import Group
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import JsonResponse
from django.db.models import Count
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views.decorators.http import require_POST
from collections import Counter

from django.db.models import ProtectedError
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import DjangoModelPermissions, IsAuthenticated

# Formularios para el CRUD manual (plantillas HTML)
from .forms import (
    VehiculoForm, CambiarEstadoForm, RegistroForm,
    RolForm, UsuarioForm, ConductorForm, RutaForm, ParadaForm,
    EstadoViajeForm, ViajeForm, EventoForm, IncidenciaForm,
    FormularioGrupo, CasillasPermisos,
)

# Clases base del CRUD web (ver crud_base.py)
from .crud_base import (
    CrudListView, CrudDetailView, CrudCreateView, CrudUpdateView, CrudDeleteView,
)


# 1. Importamos todos los modelos de datos
from .models import (
    Rol, Usuario, Conductor, Vehiculo, Ruta, Parada,
    EstadoViaje, Viaje, Evento, Incidencia, Auditoria,
)

# 2. Importamos los serializadores
from .serializer import (
    RolSerializer, UsuarioSerializer, ConductorSerializer,
    VehiculoSerializer, RutaSerializer, ParadaSerializer,
    EstadoViajeSerializer, ViajeSerializer, EventoSerializer,
    IncidenciaSerializer, AuditoriaSerializer,
)


# PÁGINA DE BIENVENIDA: la única vista PÚBLICA obligatoria del sistema
# (no lleva @login_required). Todo el CRUD exige iniciar sesión.
def inicio(request):
    # request.session guarda datos del usuario entre una página y otra
    # (Django los almacena en la tabla django_session de la base de datos).
    # Funciona también para visitantes sin sesión iniciada.

    # Almacenar data en SESSION
    if request.user.is_authenticated:
        request.session['mensaje_bienvenida'] = f'¡Bienvenido, {request.user.username}!'
    else:
        request.session['mensaje_bienvenida'] = 'Bienvenido al Sistema de Gestión'

    # Obtener data desde SESSION
    mensaje_bienvenida = request.session.get('mensaje_bienvenida')

    # Remover data desde SESSION
    if 'mensaje_bienvenida' in request.session:
        del request.session['mensaje_bienvenida']

    return render(request, 'gestion_transporte/inicio.html', {'message': mensaje_bienvenida})


# REGISTRO de usuarios (vista basada en función).
# No lleva @login_required: tiene que poder usarla quien aún no tiene cuenta.
def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) 
            messages.success(request, "Registro exitoso. ¡Bienvenido!")
            return redirect('/')
        else:
            messages.error(request, "No ha sido posible registrarlo. Por favor revise el formulario por errores.")
    else:
        form = RegistroForm()
    return render(request, 'registration/registro.html', {'form': form})


# VISTA PROTEGIDA "a mano": en vez de @login_required, revisamos nosotros
# mismos si el usuario está autenticado. Muestra los datos de la sesión.
def vista_protegida(request):
    if not request.user.is_authenticated:
        # Redirecciona a login si el usuario no está autenticado
        return redirect('login')
    return render(request, 'gestion_transporte/vista_protegida.html', {
        'expira_en': request.session.get_expiry_age() // 60,          # minutos
        'expira_al_cerrar': request.session.get_expire_at_browser_close(),
    })



@login_required
@require_POST
def logout_view(request):
    # Cierra la sesión del usuario y limpia la data de SESSION
    logout(request)
    # Redirige a la página de inicio de sesión
    return redirect('login')


# ============================================================
# CRUD MANUAL DE VEHÍCULOS (vistas basadas en clases)
# ============================================================
# LoginRequiredMixin va SIEMPRE primero (a la izquierda): antes de ejecutar
# la vista exige haber iniciado sesión. Después, PermissionRequiredMixin revisa
# que el usuario tenga el permiso de la operación ("aplicacion.accion_modelo");
# si no lo tiene, responde 403 (ver templates/403.html).


# LISTAR: ListView entrega la lista de objetos a la plantilla.
# Con ?ver=habilitados o ?ver=deshabilitados se filtra la lista.
class VehiculoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'gestion_transporte.view_vehiculo'
    model = Vehiculo
    template_name = 'gestion_transporte/vehiculos/lista_vehiculos.html'
    # ListView entrega los registros a la plantilla en la variable object_list

    def get_queryset(self):
        queryset = Vehiculo.objects.all().order_by('patente')
        ver = self.request.GET.get('ver', 'todos')
        if ver == 'habilitados':
            queryset = queryset.filter(habilitado=True)
        elif ver == 'deshabilitados':
            queryset = queryset.filter(habilitado=False)
        return queryset

    def get_context_data(self, **kwargs):
        # Agregamos "ver" para marcar el botón de filtro activo
        context = super().get_context_data(**kwargs)
        context['ver'] = self.request.GET.get('ver', 'todos')
        return context


# CONSULTAR: DetailView busca el objeto por su pk (y da 404 si no existe).
class VehiculoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'gestion_transporte.view_vehiculo'
    model = Vehiculo
    template_name = 'gestion_transporte/vehiculos/detalle_vehiculo.html'
    context_object_name = 'vehiculo'


# CREAR: CreateView muestra el formulario vacío (GET) y lo guarda (POST).
class VehiculoCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    permission_required = 'gestion_transporte.add_vehiculo'
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'gestion_transporte/vehiculos/crear_vehiculo.html'
    success_url = reverse_lazy('listado_vehiculos')
    success_message = 'Vehículo %(patente)s creado correctamente.'


# EDITAR: UpdateView carga el formulario con los datos del objeto existente.
class VehiculoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'gestion_transporte.change_vehiculo'
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'gestion_transporte/vehiculos/editar_vehiculo.html'
    context_object_name = 'vehiculo'
    success_message = 'Vehículo %(patente)s actualizado.'

    def get_success_url(self):
        # Después de guardar, volvemos al detalle del vehículo
        return reverse_lazy('detalle_vehiculo', kwargs={'pk': self.object.pk})


# HABILITAR / DESHABILITAR (eliminado lógico).
# No borra el registro: el formulario envía habilitado=True o habilitado=False
# y form_valid guarda el cambio y redirige al listado.
# Es una modificación del registro, por eso exige el permiso "change".
class CambiarEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'gestion_transporte.change_vehiculo'
    model = Vehiculo
    form_class = CambiarEstadoForm
    http_method_names = ['post']   # solo POST: no se puede cambiar con un simple enlace

    def form_valid(self, form):
        self.object = form.save()
        accion = 'habilitado' if self.object.habilitado else 'deshabilitado'
        messages.success(self.request, f'Vehículo {self.object.patente} {accion}.')
        # Si la petición viene de fetch (JavaScript), respondemos con JSON;
        # el navegador recarga la página y ahí se muestra el mensaje.
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'habilitado': self.object.habilitado})
        return redirect('listado_vehiculos')


# ELIMINAR: DeleteView (borrado físico). Distinto de "deshabilitar":
# aquí el registro desaparece de la base de datos. Si el vehículo tiene
# viajes asociados (PROTECT), no se permite y se explica por qué.
# Hereda de CrudDeleteView, que ya exige "gestion_transporte.delete_vehiculo".
class VehiculoDeleteView(CrudDeleteView):
    model = Vehiculo
    urls = {
        'lista': 'listado_vehiculos',
        'detalle': 'detalle_vehiculo',
        'crear': 'crear_vehiculo',
        'editar': 'editar_vehiculo',
        'eliminar': 'eliminar_vehiculo',
    }



# CRUD WEB DE TODAS LAS ENTIDADES (vistas basadas en clases)
# ============================================================
# Cada entidad tiene sus 5 vistas: ListView, DetailView, CreateView,
# UpdateView y DeleteView. Heredan de las clases de crud_base.py, que
# incluyen LoginRequiredMixin, los mensajes y las plantillas genéricas.
#   - url_base: prefijo de sus rutas en urls.py (ej: 'conductor' -> conductor_lista)
#   - campos_lista: columnas que se muestran en el listado
#   - form_class: ModelForm definido en forms.py

# ---------- ROL ----------
class RolListView(CrudListView):
    model = Rol
    url_base = 'rol'
    campos_lista = ['nombre', 'descripcion']


class RolDetailView(CrudDetailView):
    model = Rol
    url_base = 'rol'


class RolCreateView(CrudCreateView):
    model = Rol
    url_base = 'rol'
    form_class = RolForm


class RolUpdateView(CrudUpdateView):
    model = Rol
    url_base = 'rol'
    form_class = RolForm


class RolDeleteView(CrudDeleteView):
    model = Rol
    url_base = 'rol'


# ---------- USUARIO ----------
class UsuarioListView(CrudListView):
    model = Usuario
    url_base = 'usuario'
    campos_lista = ['nombre', 'apellido', 'email', 'id_rol', 'estado']


class UsuarioDetailView(CrudDetailView):
    model = Usuario
    url_base = 'usuario'


class UsuarioCreateView(CrudCreateView):
    model = Usuario
    url_base = 'usuario'
    form_class = UsuarioForm


class UsuarioUpdateView(CrudUpdateView):
    model = Usuario
    url_base = 'usuario'
    form_class = UsuarioForm


class UsuarioDeleteView(CrudDeleteView):
    model = Usuario
    url_base = 'usuario'


# ---------- CONDUCTOR ----------
class ConductorListView(CrudListView):
    model = Conductor
    url_base = 'conductor'
    campos_lista = ['nombre', 'apellido', 'rut', 'tipo_licencia', 'fecha_vencimiento_licencia', 'estado']


class ConductorDetailView(CrudDetailView):
    model = Conductor
    url_base = 'conductor'


class ConductorCreateView(CrudCreateView):
    model = Conductor
    url_base = 'conductor'
    form_class = ConductorForm


class ConductorUpdateView(CrudUpdateView):
    model = Conductor
    url_base = 'conductor'
    form_class = ConductorForm


class ConductorDeleteView(CrudDeleteView):
    model = Conductor
    url_base = 'conductor'


# ---------- RUTA ----------
class RutaListView(CrudListView):
    model = Ruta
    url_base = 'ruta'
    campos_lista = ['nombre', 'origen', 'destino', 'distancia_km', 'estado']


class RutaDetailView(CrudDetailView):
    model = Ruta
    url_base = 'ruta'


class RutaCreateView(CrudCreateView):
    model = Ruta
    url_base = 'ruta'
    form_class = RutaForm


class RutaUpdateView(CrudUpdateView):
    model = Ruta
    url_base = 'ruta'
    form_class = RutaForm


class RutaDeleteView(CrudDeleteView):
    model = Ruta
    url_base = 'ruta'


# ---------- PARADA ----------
class ParadaListView(CrudListView):
    model = Parada
    url_base = 'parada'
    campos_lista = ['id_ruta', 'orden', 'nombre', 'ubicacion', 'hora_estimada']


class ParadaDetailView(CrudDetailView):
    model = Parada
    url_base = 'parada'


class ParadaCreateView(CrudCreateView):
    model = Parada
    url_base = 'parada'
    form_class = ParadaForm


class ParadaUpdateView(CrudUpdateView):
    model = Parada
    url_base = 'parada'
    form_class = ParadaForm


class ParadaDeleteView(CrudDeleteView):
    model = Parada
    url_base = 'parada'


# ---------- ESTADO DE VIAJE ----------
class EstadoViajeListView(CrudListView):
    model = EstadoViaje
    url_base = 'estado_viaje'
    campos_lista = ['nombre', 'descripcion']


class EstadoViajeDetailView(CrudDetailView):
    model = EstadoViaje
    url_base = 'estado_viaje'


class EstadoViajeCreateView(CrudCreateView):
    model = EstadoViaje
    url_base = 'estado_viaje'
    form_class = EstadoViajeForm


class EstadoViajeUpdateView(CrudUpdateView):
    model = EstadoViaje
    url_base = 'estado_viaje'
    form_class = EstadoViajeForm


class EstadoViajeDeleteView(CrudDeleteView):
    model = EstadoViaje
    url_base = 'estado_viaje'


# ---------- VIAJE ----------
class ViajeListView(CrudListView):
    model = Viaje
    url_base = 'viaje'
    campos_lista = ['fecha_viaje', 'id_ruta', 'id_conductor', 'id_vehiculo', 'id_estado', 'hora_salida_programada']


class ViajeDetailView(CrudDetailView):
    model = Viaje
    url_base = 'viaje'


class ViajeCreateView(CrudCreateView):
    model = Viaje
    url_base = 'viaje'
    form_class = ViajeForm


class ViajeUpdateView(CrudUpdateView):
    model = Viaje
    url_base = 'viaje'
    form_class = ViajeForm


class ViajeDeleteView(CrudDeleteView):
    model = Viaje
    url_base = 'viaje'


# ---------- EVENTO ----------
class EventoListView(CrudListView):
    model = Evento
    url_base = 'evento'
    campos_lista = ['fecha_hora', 'id_viaje', 'tipo_evento', 'id_usuario']


class EventoDetailView(CrudDetailView):
    model = Evento
    url_base = 'evento'


class EventoCreateView(CrudCreateView):
    model = Evento
    url_base = 'evento'
    form_class = EventoForm


class EventoUpdateView(CrudUpdateView):
    model = Evento
    url_base = 'evento'
    form_class = EventoForm


class EventoDeleteView(CrudDeleteView):
    model = Evento
    url_base = 'evento'


# ---------- INCIDENCIA ----------
class IncidenciaListView(CrudListView):
    model = Incidencia
    url_base = 'incidencia'
    campos_lista = ['fecha_hora', 'id_viaje', 'tipo', 'gravedad', 'estado']


class IncidenciaDetailView(CrudDetailView):
    model = Incidencia
    url_base = 'incidencia'


class IncidenciaCreateView(CrudCreateView):
    model = Incidencia
    url_base = 'incidencia'
    form_class = IncidenciaForm


class IncidenciaUpdateView(CrudUpdateView):
    model = Incidencia
    url_base = 'incidencia'
    form_class = IncidenciaForm


class IncidenciaDeleteView(CrudDeleteView):
    model = Incidencia
    url_base = 'incidencia'


# ---------- AUDITORÍA (solo lectura) ----------
# Solo ListView y DetailView: una bitácora de auditoría no se crea, edita ni
# borra a mano, porque perdería su valor como registro confiable de lo ocurrido.
# Justificación técnica documentada en el README.
class AuditoriaListView(CrudListView):
    model = Auditoria
    url_base = 'auditoria'
    solo_lectura = True
    campos_lista = ['fecha_hora', 'id_usuario', 'accion', 'tabla_afectada', 'id_registro']


class AuditoriaDetailView(CrudDetailView):
    model = Auditoria
    url_base = 'auditoria'
    solo_lectura = True


# ============================================================
# GRUPOS Y PERMISOS (modelo Group de la aplicación "auth")
# ============================================================
# Un grupo reúne permisos y usuarios: quien pertenece a un grupo hereda sus
# permisos. Los permisos de Group son auth.view_group, auth.add_group,
# auth.change_group y auth.delete_group.

# Mixin propio con la configuración común a las vistas de grupos.
# LoginRequiredMixin va antes de PermissionRequiredMixin.
class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group
    success_url = reverse_lazy('grupo_lista')


class ListadoGrupos(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'gestion_transporte/grupo/lista_grupos.html'

    def get_queryset(self):
        # Contamos permisos y usuarios de cada grupo en la misma consulta
        return (Group.objects.order_by('name')
                .annotate(total_permisos=Count('permissions', distinct=True),
                          total_usuarios=Count('user', distinct=True)))


class CrearGrupo(GrupoBaseMixin, SuccessMessageMixin, CreateView):
    permission_required = 'auth.add_group'
    form_class = FormularioGrupo
    template_name = 'gestion_transporte/grupo/formulario_grupo.html'
    success_message = 'Grupo "%(name)s" creado correctamente.'


class ActualizarGrupo(GrupoBaseMixin, SuccessMessageMixin, UpdateView):
    permission_required = 'auth.change_group'
    form_class = FormularioGrupo
    template_name = 'gestion_transporte/grupo/formulario_grupo.html'
    success_message = 'Grupo "%(name)s" actualizado.'


class EliminarGrupo(GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'gestion_transporte/grupo/eliminar_grupo.html'

    def form_valid(self, form):
        messages.success(self.request, f'Grupo "{self.object.name}" eliminado.')
        return super().form_valid(form)


# DETALLE DEL GRUPO como vista basada en función (FBV).
# @login_required va antes de @permission_required: primero exige iniciar
# sesión y luego el permiso. Con raise_exception=True, un usuario conectado
# sin el permiso recibe un 403 (en vez de volver al login).
@login_required
@permission_required('auth.view_group', raise_exception=True)
def detalle_grupo(request, pk):
    grupo = get_object_or_404(Group, pk=pk)
    permisos = (grupo.permissions.select_related('content_type')
                .order_by('content_type__model', 'codename'))
    etiqueta = CasillasPermisos(queryset=permisos).label_from_instance
    return render(request, 'gestion_transporte/grupo/detalle_grupo.html', {
        'grupo': grupo,
        'permisos': [etiqueta(p) for p in permisos],
        'usuarios': grupo.user_set.order_by('username'),
    })


# 3. ViewSets: cada uno entrega el CRUD completo de su modelo
#    (GET lista/detalle, POST, PUT, PATCH y DELETE)
#
#    Protección de la API:
#    - authentication_classes: CÓMO se reconoce al usuario (la sesión de Django,
#      la misma del login en /accounts/login/).
#    - permission_classes: QUIÉN puede entrar y QUÉ puede hacer.
#      IsAuthenticated rechaza (403) a quien no inició sesión.
#      PermisosDelModelo exige los mismos permisos de Django que las páginas web
#      (view, add, change, delete). Sin ella, un usuario sin permisos podría
#      saltarse las restricciones de la web usando la API directamente.

class PermisosDelModelo(DjangoModelPermissions):
    """DjangoModelPermissions, pero exigiendo también el permiso "view" para
    consultar (por defecto DRF deja hacer GET sin revisar permisos)."""
    perms_map = {
        **DjangoModelPermissions.perms_map,
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'HEAD': ['%(app_label)s.view_%(model_name)s'],
    }


class ModelViewSetSeguro(viewsets.ModelViewSet):
    """ModelViewSet que no falla (error 500) al borrar un registro protegido.

    Si otros registros dependen del que se quiere eliminar (on_delete=PROTECT),
    Django lanza ProtectedError. Aquí se captura y se responde 409 Conflict con
    un mensaje claro, igual que hace la DeleteView del CRUD web.
    """

    # swagger_auto_schema documenta en Swagger/ReDoc las respuestas posibles
    @swagger_auto_schema(responses={
        204: 'Eliminado correctamente.',
        403: 'Sin sesión iniciada o sin el permiso "delete" del modelo.',
        404: 'No existe un registro con ese id.',
        409: 'No se puede eliminar: otros registros dependen de este (on_delete=PROTECT).',
    })
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as e:
            # Cuenta los registros que impiden el borrado, por tipo
            conteo = Counter(
                str(obj._meta.verbose_name_plural).capitalize()
                for obj in e.protected_objects
            )
            dependientes = ', '.join(f'{nombre}: {n}' for nombre, n in conteo.items())
            return Response(
                {'detail': f'No se puede eliminar: hay registros que dependen de este ({dependientes}).'},
                status=status.HTTP_409_CONFLICT,
            )


class RolViewSet(ModelViewSetSeguro):
    """Roles del personal, por ejemplo Administrador, Operador o Supervisor.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_rol).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Rol.objects.all()
    serializer_class = RolSerializer


class UsuarioViewSet(ModelViewSetSeguro):
    """Usuarios del negocio (personal que registra eventos e incidencias). La contraseña se guarda encriptada.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_usuario).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer


class ConductorViewSet(ModelViewSetSeguro):
    """Conductores con sus datos personales, su licencia y su estado (disponible, en viaje o inactivo).

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_conductor).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Conductor.objects.all()
    serializer_class = ConductorSerializer


class VehiculoViewSet(ModelViewSetSeguro):
    """Vehículos de la flota. El campo "habilitado" permite el eliminado lógico.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_vehiculo).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Vehiculo.objects.all()
    serializer_class = VehiculoSerializer


class RutaViewSet(ModelViewSetSeguro):
    """Rutas de transporte con origen, destino, distancia y duración estimada.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_ruta).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Ruta.objects.all()
    serializer_class = RutaSerializer


class ParadaViewSet(ModelViewSetSeguro):
    """Paradas de cada ruta, con su orden y hora estimada.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_parada).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Parada.objects.all()
    serializer_class = ParadaSerializer


class EstadoViajeViewSet(ModelViewSetSeguro):
    """Estados posibles de un viaje (programado, en curso, finalizado, etc.).

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_estadoviaje).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = EstadoViaje.objects.all()
    serializer_class = EstadoViajeSerializer


class ViajeViewSet(ModelViewSetSeguro):
    """Viajes programados con su ruta, conductor, vehículo, estado, fecha y horarios.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_viaje).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Viaje.objects.all()
    serializer_class = ViajeSerializer


class EventoViewSet(ModelViewSetSeguro):
    """Eventos registrados durante un viaje (salida, llegada, cambios de estado).

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_evento).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Evento.objects.all()
    serializer_class = EventoSerializer


class IncidenciaViewSet(ModelViewSetSeguro):
    """Incidencias ocurridas en un viaje, con su gravedad y estado.

    Cada operación exige su permiso de Django: view para consultar, add para
    crear, change para modificar y delete para eliminar
    (gestion_transporte.<accion>_incidencia).
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Incidencia.objects.all()
    serializer_class = IncidenciaSerializer


# Auditoría es una bitácora: en la API también es de solo lectura (solo GET),
# igual que en el CRUD web. POST, PUT, PATCH y DELETE responden 405.
class AuditoriaViewSet(viewsets.ReadOnlyModelViewSet):
    """Bitácora de acciones del sistema, de solo lectura.

    No se puede crear, modificar ni eliminar desde la API. Para consultarla se
    necesita el permiso gestion_transporte.view_auditoria.
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated, PermisosDelModelo]
    queryset = Auditoria.objects.all()
    serializer_class = AuditoriaSerializer