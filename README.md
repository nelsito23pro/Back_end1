# Back_end1 — Sistema de Gestión de Transporte

Proyecto desarrollado en Django para la gestión de vehículos, choferes y rutas.

## 🚀 Requisitos previos

- Python 3.10+
- pip
- Git

## 📦 Instalación

1. Clonar el repositorio
```bash
git clone https://github.com/nelsito23pro/Back_end1.git
cd Back_end1
```

2. Crear el entorno virtual
```bash
python3 -m venv ambiente_1
```

3. Activar el entorno virtual
```bash
source ambiente_1/bin/activate        # Linux / Mac
.\ambiente_1\Scripts\Activate.ps1     # Windows (PowerShell)
```

4. Instalar las dependencias
```bash
pip install -r requirements.txt
```

5. Aplicar las migraciones
```bash
python3 manage.py migrate
```

6. Levantar el servidor de desarrollo
```bash
python3 manage.py runserver
```

7. Abrir en el navegador


8. Comandos para el git

## 🔐 Acceso: vistas públicas y protegidas

La **página de bienvenida** (`/`) es la única vista pública del sistema: cualquier
visitante puede verla, y desde ahí puede iniciar sesión o crear una cuenta.
También son públicas, por necesidad, las páginas de **inicio de sesión**
(`/accounts/login/`) y **registro** (`/registro/`).

Todo lo demás exige haber iniciado sesión: el CRUD web (`LoginRequiredMixin`),
la página "Mi sesión" y la API REST (`IsAuthenticated`). Si un visitante intenta
entrar, se le redirige al login y, después de iniciar sesión, vuelve a la página
que quería ver.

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
(`ListView` y `DetailView`). Sus registros deben generarlos el propio sistema o los
administradores desde el panel de Django (`/admin/`), no los usuarios del CRUD.

**Usuarios del sistema (`MiUsuario`).** El modelo de autenticación no forma parte del CRUD
web porque Django ya lo gestiona de forma segura: el registro se hace en `/registro/` y la
administración (contraseñas, permisos y grupos) en `/admin/` mediante `UserAdmin`. La
entidad `Usuario` del modelo de negocio sí tiene CRUD completo; su contraseña se guarda
encriptada.