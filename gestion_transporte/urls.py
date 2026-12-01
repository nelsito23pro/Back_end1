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
]