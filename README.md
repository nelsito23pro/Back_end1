# Back_end1 — Sistema de Gestión de Transporte

Proyecto desarrollado en Django para la gestión de vehículos, choferes y rutas.

📄 **Evidencias de funcionamiento:** [Evidencias.pdf](Evidencias.pdf)
(ListView, DetailView, CreateView, UpdateView, DeleteView, navegación, vista pública,
URLs visibles y registros del servidor).

🗄️ **Scripts SQL:** [sql/01_crear_base_datos.sql](sql/01_crear_base_datos.sql) y
[sql/02_crear_usuario_permisos.sql](sql/02_crear_usuario_permisos.sql).
Variables de entorno: ver [.env.example](.env.example).

📘 **Documentación de la API:** Swagger en `/swagger/` y ReDoc en `/redoc/` (ver más abajo).

## 🚀 Requisitos previos

- Python 3.10+
- pip
- MySQL 8

## 📦 Instalación

1. Crear y activar el entorno virtual (Windows, PowerShell)
```bash
py -m venv ambiente_1
.\ambiente_1\Scripts\Activate.ps1
```

2. Instalar las dependencias
```bash
pip install -r requirements.txt
```

3. Crear la base de datos y el usuario de la aplicación (como root de MySQL)
```bash
mysql -u root -p < sql/01_crear_base_datos.sql
mysql -u root -p < sql/02_crear_usuario_permisos.sql
```
- `01_crear_base_datos.sql`: crea la base `back_end1` con todas sus tablas, llaves e índices.
- `02_crear_usuario_permisos.sql`: crea el usuario `transporte_app`, con permisos **solo**
  sobre `back_end1`. La aplicación nunca se conecta como root (principio de mínimo privilegio).

4. Configurar el archivo `.env` a partir de la plantilla y escribir la contraseña del usuario
```bash
copy .env.example .env
```

5. Verificar las migraciones (si se usó el script 1, Django indica que no hay nada que aplicar;
   también se puede omitir el script 1 y crear las tablas solo con este comando)
```bash
python manage.py migrate
```

6. Crear un superusuario para entrar al panel `/admin/`
```bash
python manage.py createsuperuser
```

7. Crear los grupos de ejemplo con sus permisos (Operadores y Supervisores)
```bash
python manage.py crear_grupos
```

8. Levantar el servidor de desarrollo y abrir http://127.0.0.1:8000/
```bash
python manage.py runserver
```

## 🔐 Acceso: vistas públicas y protegidas

La **página de bienvenida** (`/`) es la única vista pública del sistema: cualquier
visitante puede verla, y desde ahí puede iniciar sesión o crear una cuenta.
También son públicas, por necesidad, las páginas de **inicio de sesión**
(`/accounts/login/`) y **registro** (`/registro/`).

Todo lo demás exige haber iniciado sesión: el CRUD web (`LoginRequiredMixin`),
la página "Mi sesión" y la API REST (`IsAuthenticated`). Si un visitante intenta
entrar, se le redirige al login y, después de iniciar sesión, vuelve a la página
que quería ver. Además, cada operación exige su permiso (ver la sección siguiente).

## 👥 Grupos y permisos

Django crea 4 permisos por modelo con el formato `aplicacion.accion_modelo`
(`view`, `add`, `change` y `delete`), por ejemplo `gestion_transporte.delete_conductor`.
Un usuario hereda los permisos de los grupos a los que pertenece.

| Grupo | Puede |
|---|---|
| **Operadores** | Consultar todo. Crear y modificar viajes, eventos, incidencias, vehículos, conductores, rutas y paradas. **No elimina.** |
| **Supervisores** | Todo lo de Operadores, además eliminar, administrar roles, usuarios y estados de viaje, y consultar los grupos. |
| Superusuario | Todo, incluida la administración de grupos. |

Auditoría es de solo lectura para todos. Los grupos se crean con `python manage.py crear_grupos`
y se administran en **Mantenedores → Grupos y permisos** (`/grupos/`) o en `/admin/`.

**Cómo se aplica:**
- **CBV:** `LoginRequiredMixin` + `PermissionRequiredMixin`. En `crud_base.py` el permiso se
  calcula según la vista (`ListView`/`DetailView` → view, `CreateView` → add,
  `UpdateView` → change, `DeleteView` → delete). Las vistas de vehículos y de grupos lo
  declaran con `permission_required`.
- **FBV:** el detalle de un grupo (`detalle_grupo`) usa `@login_required` y
  `@permission_required('auth.view_group', raise_exception=True)`.
- **API REST:** `DjangoModelPermissions` exige los mismos permisos que la web, así la API no
  sirve para saltarse las restricciones.
- **Plantillas:** los botones y opciones del menú se muestran solo si el usuario tiene el
  permiso (`{% if perms.gestion_transporte.add_vehiculo %}`). Es solo una mejora visual:
  la protección real está en las vistas.

Sin sesión, el sistema redirige al login. Con sesión pero sin permiso, responde
**403 Acceso denegado** (`templates/403.html`). Un usuario recién registrado no tiene
grupo: puede ver la portada y "Mi sesión" hasta que un administrador lo asigne a un grupo.

## 📘 Documentación de la API (Swagger y ReDoc)

La documentación se genera automáticamente con **drf-yasg** a partir de los ViewSets,
los serializadores y las rutas de la API. No hay que escribirla a mano: si se agrega un
campo o un endpoint, aparece solo.

| URL | Qué es |
|---|---|
| http://127.0.0.1:8000/swagger/ | **Swagger UI**: interactiva. Cada endpoint tiene el botón *Try it out* para probarlo desde el navegador. |
| http://127.0.0.1:8000/redoc/ | **ReDoc**: documentación de solo lectura, ordenada por recurso, cómoda para leer. |
| http://127.0.0.1:8000/swagger.json | Esquema OpenAPI 2.0 en bruto (también `/swagger.yaml`). |

- **Acceso:** las tres URL exigen haber iniciado sesión (`login_required`). Sin sesión,
  redirigen al login y luego vuelven a la documentación. También están en
  **Mantenedores → Documentación API**.
- **Autenticación al probar:** la API usa la sesión de Django (`SessionAuthentication`),
  así que *Try it out* funciona con el usuario conectado. Swagger muestra ese usuario y un
  botón *Django Logout*. El token CSRF se envía automáticamente.
- **Permisos al probar:** la documentación muestra todos los endpoints, pero al ejecutarlos
  la API revisa los permisos del usuario. Por ejemplo, un Operador que prueba
  `DELETE /api/conductores/{id_conductor}/` recibe **403**.
- **Descripciones:** salen del docstring de cada ViewSet en `views.py`. Las respuestas de
  eliminar (204, 403, 404 y 409) se documentan con `@swagger_auto_schema`.
- **Configuración:** `drf_yasg` en `INSTALLED_APPS` y `SWAGGER_SETTINGS` en `settings.py`.
  Las rutas están en `proyecto_django1/urls.py` (`get_schema_view`).

## 🗂️ CRUD web (vistas basadas en clases)

Además de la API REST (`/api/`), cada entidad del modelo de datos tiene un CRUD web
construido con las vistas genéricas nativas de Django. Todas las vistas exigen
haber iniciado sesión (`LoginRequiredMixin`).

| Entidad | Ruta | ListView | DetailView | CreateView | UpdateView | DeleteView |
|---|---|:-:|:-:|:-:|:-:|:-:|
| Vehículo | `/vehiculos/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Conductor | `/conductores/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ruta | `/rutas/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Parada | `/paradas/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Viaje | `/viajes/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Estado de viaje | `/estados-viaje/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Evento | `/eventos/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Incidencia | `/incidencias/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Rol | `/roles/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Usuario | `/usuarios/` | ✅ | ✅ | ✅ | ✅ | ✅ |
| Auditoría | `/auditorias/` | ✅ | ✅ | ❌ | ❌ | ❌ |

Cada entidad usa estas rutas (definidas en `gestion_transporte/urls.py`):
`<ruta>/` (listar), `<ruta>/nuevo/` (crear), `<ruta>/<id>/` (detalle),
`<ruta>/<id>/editar/` (editar) y `<ruta>/<id>/eliminar/` (eliminar).

**Organización del código**

- `gestion_transporte/crud_base.py`: clases base que heredan de `ListView`, `DetailView`,
  `CreateView`, `UpdateView` y `DeleteView`, con la lógica común (login obligatorio,
  mensajes, paginación y control de eliminación).
- `gestion_transporte/views.py`: las 5 vistas de cada entidad (por ejemplo `ConductorListView`,
  `ConductorDeleteView`), donde solo se declara el modelo, el formulario y las columnas.
- `gestion_transporte/forms.py`: un `ModelForm` por entidad.
- `gestion_transporte/templates/gestion_transporte/crud/`: plantillas genéricas compartidas
  (lista, detalle, formulario y confirmación de eliminación).

**Eliminación segura:** antes de eliminar se revisan las relaciones. Si otros registros
dependen del que se quiere borrar (`on_delete=PROTECT`, por ejemplo una ruta con viajes),
la eliminación se bloquea y se explica el motivo. Si hay registros que se borrarán en
cascada (`on_delete=CASCADE`, por ejemplo los eventos de un viaje), se avisan antes de confirmar.

**Vehículos:** además de la `DeleteView` (borrado físico), tienen eliminado lógico con el
campo `habilitado` (botón Habilitar/Deshabilitar). Los vehículos deshabilitados no se
ofrecen al programar nuevos viajes.

### Justificación técnica de las vistas omitidas

**Auditoría (sin CreateView, UpdateView ni DeleteView).** La tabla `auditoria` es una
bitácora: registra quién hizo qué acción, sobre qué tabla y cuándo. Su valor está en ser
un registro confiable e inalterable de lo ocurrido. Si se pudiera crear, editar o borrar
desde la interfaz web, cualquier usuario podría falsificar u ocultar acciones, y la
auditoría dejaría de servir como evidencia. Por eso solo se permite consultarla
(`ListView` y `DetailView`), y en la API `/api/auditorias/` solo acepta GET
(`ReadOnlyModelViewSet`). Sus registros deben generarlos el propio sistema o los
administradores desde el panel de Django (`/admin/`), no los usuarios del CRUD.

**Usuarios del sistema (`MiUsuario`).** El modelo de autenticación no forma parte del CRUD
web porque Django ya lo gestiona de forma segura: el registro se hace en `/registro/` y la
administración (contraseñas, permisos y grupos) en `/admin/` mediante `UserAdmin`. La
entidad `Usuario` del modelo de negocio sí tiene CRUD completo; su contraseña se guarda
encriptada.