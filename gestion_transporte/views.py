from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.views.decorators.http import require_POST
from rest_framework import viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated

# Formularios para el CRUD manual (plantillas HTML)
from .forms import VehiculoForm, CambiarEstadoForm, RegistroForm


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


# Vista de la página de inicio (la interfaz HTML)
# @login_required protege vistas basadas en FUNCIONES (FBV);
# en las vistas basadas en CLASES se usa LoginRequiredMixin.
@login_required
def inicio(request):
    # request.session guarda datos del usuario entre una página y otra
    # (Django los almacena en la tabla django_session de la base de datos).

    # Almacenar data en SESSION
    request.session['mensaje_bienvenida'] = f'¡Bienvenido, {request.user.username}!'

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
            login(request, user)   # deja la sesión iniciada de inmediato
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


# CERRAR SESIÓN con una vista propia (FBV).
# logout() cierra la sesión y borra TODA la data de request.session.
# @require_POST: así nadie puede cerrarte la sesión con un simple enlace.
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
# la vista revisa si hay sesión iniciada; si no, redirige a /accounts/login/
# guardando en ?next= la página que se quería ver.

# LISTAR: ListView entrega la lista de objetos a la plantilla.
# Con ?ver=habilitados o ?ver=deshabilitados se filtra la lista.
class VehiculoListView(LoginRequiredMixin, ListView):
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
class VehiculoDetailView(LoginRequiredMixin, DetailView):
    model = Vehiculo
    template_name = 'gestion_transporte/vehiculos/detalle_vehiculo.html'
    context_object_name = 'vehiculo'


# CREAR: CreateView muestra el formulario vacío (GET) y lo guarda (POST).
class VehiculoCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'gestion_transporte/vehiculos/crear_vehiculo.html'
    success_url = reverse_lazy('listado_vehiculos')
    success_message = 'Vehículo %(patente)s creado correctamente.'


# EDITAR: UpdateView carga el formulario con los datos del objeto existente.
class VehiculoUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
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
class CambiarEstadoView(LoginRequiredMixin, UpdateView):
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


# 3. ViewSets: cada uno entrega el CRUD completo de su modelo
#    (GET lista/detalle, POST, PUT, PATCH y DELETE)
#
#    Protección de la API:
#    - authentication_classes: CÓMO se reconoce al usuario (la sesión de Django,
#      la misma del login en /accounts/login/).
#    - permission_classes: QUIÉN puede entrar. IsAuthenticated rechaza (403)
#      a quien no inició sesión. Sin esta línea la API seguiría abierta.

class RolViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Rol.objects.all()
    serializer_class = RolSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer


class ConductorViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Conductor.objects.all()
    serializer_class = ConductorSerializer


class VehiculoViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Vehiculo.objects.all()
    serializer_class = VehiculoSerializer


class RutaViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Ruta.objects.all()
    serializer_class = RutaSerializer


class ParadaViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Parada.objects.all()
    serializer_class = ParadaSerializer


class EstadoViajeViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = EstadoViaje.objects.all()
    serializer_class = EstadoViajeSerializer


class ViajeViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Viaje.objects.all()
    serializer_class = ViajeSerializer


class EventoViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Evento.objects.all()
    serializer_class = EventoSerializer


class IncidenciaViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Incidencia.objects.all()
    serializer_class = IncidenciaSerializer


class AuditoriaViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Auditoria.objects.all()
    serializer_class = AuditoriaSerializer