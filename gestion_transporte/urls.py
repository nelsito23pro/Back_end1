from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

#el router genera automaticmante las rutas de cas viewset

router = DefaultRouter()
router.register(r'roles', views.RolViewSet)
router.register(r'usuarios', views.UsuarioViewSet)
router.register(r'conductores', views.ConductorViewSet)
router.register(r'vehiculos', views.VehiculoViewSet)
router.register(r'rutas', views.RutaViewSet)
router.register(r'paradas', views.ParadaViewSet)
router.register(r'estados-viaje', views.EstadoViajeViewSet)
router.register(r'viajes', views.ViajeViewSet)
router.register(r'eventos', views.EventoViewSet)
router.register(r'incidencias', views.IncidenciaViewSet)
router.register(r'auditorias', views.AuditoriaViewSet)

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('protegida/', views.vista_protegida, name='vista_protegida'),
    path('salir/', views.logout_view, name='logout_view'),
    path('api/', include(router.urls)),

    # CRUD manual de vehículos (plantillas HTML)
    # Las vistas basadas en clases se registran con .as_view()
    path('vehiculos/', views.VehiculoListView.as_view(), name='listado_vehiculos'),
    path('vehiculos/nuevo/', views.VehiculoCreateView.as_view(), name='crear_vehiculo'),
    path('vehiculos/<int:pk>/', views.VehiculoDetailView.as_view(), name='detalle_vehiculo'),
    path('vehiculos/<int:pk>/editar/', views.VehiculoUpdateView.as_view(), name='editar_vehiculo'),
    path('vehiculos/<int:pk>/estado/', views.CambiarEstadoView.as_view(), name='cambiar_estado'),
    path('vehiculos/<int:pk>/eliminar/', views.VehiculoDeleteView.as_view(), name='eliminar_vehiculo'),

    # ------------------------------------------------------------
    # CRUD web del resto de las entidades
    # Cada una: listar, crear, detalle, editar y eliminar.
    # Detalle, edición y eliminación reciben el id del registro (<int:pk>).
    # ------------------------------------------------------------

    # Roles
    path('roles/', views.RolListView.as_view(), name='rol_lista'),
    path('roles/nuevo/', views.RolCreateView.as_view(), name='rol_crear'),
    path('roles/<int:pk>/', views.RolDetailView.as_view(), name='rol_detalle'),
    path('roles/<int:pk>/editar/', views.RolUpdateView.as_view(), name='rol_editar'),
    path('roles/<int:pk>/eliminar/', views.RolDeleteView.as_view(), name='rol_eliminar'),

    # Usuarios (del negocio; el login usa MiUsuario)
    path('usuarios/', views.UsuarioListView.as_view(), name='usuario_lista'),
    path('usuarios/nuevo/', views.UsuarioCreateView.as_view(), name='usuario_crear'),
    path('usuarios/<int:pk>/', views.UsuarioDetailView.as_view(), name='usuario_detalle'),
    path('usuarios/<int:pk>/editar/', views.UsuarioUpdateView.as_view(), name='usuario_editar'),
    path('usuarios/<int:pk>/eliminar/', views.UsuarioDeleteView.as_view(), name='usuario_eliminar'),

    # Conductores
    path('conductores/', views.ConductorListView.as_view(), name='conductor_lista'),
    path('conductores/nuevo/', views.ConductorCreateView.as_view(), name='conductor_crear'),
    path('conductores/<int:pk>/', views.ConductorDetailView.as_view(), name='conductor_detalle'),
    path('conductores/<int:pk>/editar/', views.ConductorUpdateView.as_view(), name='conductor_editar'),
    path('conductores/<int:pk>/eliminar/', views.ConductorDeleteView.as_view(), name='conductor_eliminar'),

    # Rutas
    path('rutas/', views.RutaListView.as_view(), name='ruta_lista'),
    path('rutas/nuevo/', views.RutaCreateView.as_view(), name='ruta_crear'),
    path('rutas/<int:pk>/', views.RutaDetailView.as_view(), name='ruta_detalle'),
    path('rutas/<int:pk>/editar/', views.RutaUpdateView.as_view(), name='ruta_editar'),
    path('rutas/<int:pk>/eliminar/', views.RutaDeleteView.as_view(), name='ruta_eliminar'),

    # Paradas
    path('paradas/', views.ParadaListView.as_view(), name='parada_lista'),
    path('paradas/nuevo/', views.ParadaCreateView.as_view(), name='parada_crear'),
    path('paradas/<int:pk>/', views.ParadaDetailView.as_view(), name='parada_detalle'),
    path('paradas/<int:pk>/editar/', views.ParadaUpdateView.as_view(), name='parada_editar'),
    path('paradas/<int:pk>/eliminar/', views.ParadaDeleteView.as_view(), name='parada_eliminar'),

    # Estados de viaje
    path('estados-viaje/', views.EstadoViajeListView.as_view(), name='estado_viaje_lista'),
    path('estados-viaje/nuevo/', views.EstadoViajeCreateView.as_view(), name='estado_viaje_crear'),
    path('estados-viaje/<int:pk>/', views.EstadoViajeDetailView.as_view(), name='estado_viaje_detalle'),
    path('estados-viaje/<int:pk>/editar/', views.EstadoViajeUpdateView.as_view(), name='estado_viaje_editar'),
    path('estados-viaje/<int:pk>/eliminar/', views.EstadoViajeDeleteView.as_view(), name='estado_viaje_eliminar'),

    # Viajes
    path('viajes/', views.ViajeListView.as_view(), name='viaje_lista'),
    path('viajes/nuevo/', views.ViajeCreateView.as_view(), name='viaje_crear'),
    path('viajes/<int:pk>/', views.ViajeDetailView.as_view(), name='viaje_detalle'),
    path('viajes/<int:pk>/editar/', views.ViajeUpdateView.as_view(), name='viaje_editar'),
    path('viajes/<int:pk>/eliminar/', views.ViajeDeleteView.as_view(), name='viaje_eliminar'),

    # Eventos
    path('eventos/', views.EventoListView.as_view(), name='evento_lista'),
    path('eventos/nuevo/', views.EventoCreateView.as_view(), name='evento_crear'),
    path('eventos/<int:pk>/', views.EventoDetailView.as_view(), name='evento_detalle'),
    path('eventos/<int:pk>/editar/', views.EventoUpdateView.as_view(), name='evento_editar'),
    path('eventos/<int:pk>/eliminar/', views.EventoDeleteView.as_view(), name='evento_eliminar'),

    # Incidencias
    path('incidencias/', views.IncidenciaListView.as_view(), name='incidencia_lista'),
    path('incidencias/nuevo/', views.IncidenciaCreateView.as_view(), name='incidencia_crear'),
    path('incidencias/<int:pk>/', views.IncidenciaDetailView.as_view(), name='incidencia_detalle'),
    path('incidencias/<int:pk>/editar/', views.IncidenciaUpdateView.as_view(), name='incidencia_editar'),
    path('incidencias/<int:pk>/eliminar/', views.IncidenciaDeleteView.as_view(), name='incidencia_eliminar'),

    # Auditoría: solo lectura (ver justificación en el README)
    path('auditorias/', views.AuditoriaListView.as_view(), name='auditoria_lista'),
    path('auditorias/<int:pk>/', views.AuditoriaDetailView.as_view(), name='auditoria_detalle'),

    # Grupos y permisos (modelo Group de Django). El detalle es una FBV.
    path('grupos/', views.ListadoGrupos.as_view(), name='grupo_lista'),
    path('grupos/nuevo/', views.CrearGrupo.as_view(), name='grupo_crear'),
    path('grupos/<int:pk>/', views.detalle_grupo, name='grupo_detalle'),
    path('grupos/<int:pk>/editar/', views.ActualizarGrupo.as_view(), name='grupo_editar'),
    path('grupos/<int:pk>/eliminar/', views.EliminarGrupo.as_view(), name='grupo_eliminar'),
]