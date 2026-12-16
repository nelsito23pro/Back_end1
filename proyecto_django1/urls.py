"""
URL configuration for proyecto_django1 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.urls import path, include, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated

# DOCUMENTACIÓN DE LA API (drf-yasg)
# get_schema_view recorre las rutas de la API y genera el esquema OpenAPI
# (qué endpoints hay, qué métodos aceptan y qué campos reciben y devuelven).
# A partir de ese esquema se muestran dos interfaces:
#   - Swagger UI (/swagger/): interactiva, permite probar cada endpoint ("Try it out").
#   - ReDoc (/redoc/): documentación de solo lectura, ordenada y fácil de leer.
schema_view = get_schema_view(
    openapi.Info(
        title='API Gestión de Transporte',
        default_version='v1',
        description=(
            'API REST del sistema de gestión de transporte: vehículos, conductores, '
            'rutas, paradas, viajes, eventos, incidencias, roles, usuarios y auditoría.\n\n'
            '**Autenticación:** sesión de Django. Inicia sesión en /accounts/login/ '
            'y luego usa la API desde el mismo navegador.\n\n'
            '**Permisos:** cada operación exige el permiso de Django del modelo '
            '(view, add, change o delete), según el grupo del usuario. '
            'Sin sesión o sin permiso la API responde 403.\n\n'
            '**Fechas:** formato día-mes-año (dd-mm-aaaa).'
        ),
    ),
    # public=True: documenta todos los endpoints, aunque el usuario no tenga
    # permiso para usarlos todos (al probarlos, la API igual revisa permisos).
    public=True,
    authentication_classes=[SessionAuthentication],
    permission_classes=[IsAuthenticated],
)

urlpatterns = [
    path("admin/", admin.site.urls),
    # URLs de autenticación que trae Django: login, logout, cambio y
    # recuperación de contraseña (accounts/login/, accounts/logout/, ...)
    path('accounts/', include('django.contrib.auth.urls')),

    # Documentación de la API. login_required: sin sesión, redirige al login
    # (y después vuelve a la documentación) en vez de mostrar un error.
    path('swagger/', login_required(schema_view.with_ui('swagger', cache_timeout=0)), name='schema-swagger-ui'),
    path('redoc/', login_required(schema_view.with_ui('redoc', cache_timeout=0)), name='schema-redoc'),
    # Esquema en bruto: /swagger.json o /swagger.yaml
    re_path(r'^swagger\.(?P<format>json|yaml)$', login_required(schema_view.without_ui(cache_timeout=0)), name='schema-json'),

    path('', include('gestion_transporte.urls')),
]
