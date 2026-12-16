from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group, Permission
from django.db.models import Case, Q, Value, When

from .models import (
    MiUsuario, Rol, Usuario, Conductor, Vehiculo, Ruta, Parada,
    EstadoViaje, Viaje, Evento, Incidencia,
)


# Clases CSS de Bootstrap que usan los widgets de todos los formularios
CONTROL = 'form-control'       # cajas de texto, números, fechas, áreas de texto
SELECT = 'form-select'         # listas desplegables
CHECK = 'form-check-input'     # casillas de verificación


# Formulario de registro de usuarios.
# UserCreationForm viene preparado para el usuario NORMAL de Django (auth.User);
# como usamos MiUsuario (AUTH_USER_MODEL), hay que indicarle el modelo en Meta.
# Ya trae los campos de contraseña, su confirmación y las validaciones.
class RegistroForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = MiUsuario
        fields = ('username', 'first_name', 'last_name', 'email', 'telefono', 'fecha_nacimiento')
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Clase de Bootstrap para todos los campos (incluidas las contraseñas)
        for campo in self.fields.values():
            campo.widget.attrs['class'] = 'form-control'


# Formulario para crear y editar vehículos.
# Django arma los campos automáticamente a partir del modelo (ModelForm).
# El campo "habilitado" NO se incluye: se cambia aparte con CambiarEstadoForm,
# así nadie puede deshabilitar un vehículo desde el formulario de edición.

class VehiculoForm(forms.ModelForm):
    class Meta:
        model = Vehiculo
        fields = [
            'patente',
            'tipo',
            'marca',
            'modelo',
            'anio',
            'capacidad',
            'kilometraje',
            'estado',
        ]
        labels = {
            'anio': 'Año',
        }
        # Los widgets definen cómo se dibuja cada campo en HTML
        # y le agregan las clases de Bootstrap.
        widgets = {
            'patente': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: ABCD12'}),
            'tipo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Bus, Furgón'}),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'modelo': forms.TextInput(attrs={'class': 'form-control'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control', 'min': 1950}),
            'capacidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'kilometraje': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }


# Formulario que solo maneja el campo "habilitado".
# Lo usará la vista que habilita o deshabilita un vehículo (eliminado lógico).
class CambiarEstadoForm(forms.ModelForm):
    class Meta:
        model = Vehiculo
        fields = ['habilitado']
        widgets = {
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }




class RolForm(forms.ModelForm):
    class Meta:
        model = Rol
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Supervisor'}),
            'descripcion': forms.Textarea(attrs={'class': CONTROL, 'rows': 2,
                                                 'placeholder': 'Qué puede hacer este rol'}),
        }


class UsuarioForm(forms.ModelForm):
    """
    La contraseña se guarda ENCRIPTADA (make_password), nunca en texto plano.
    Al editar, si el campo se deja vacío se conserva la contraseña actual.
    """
    password = forms.CharField(
        label='Contraseña', required=False,
        widget=forms.PasswordInput(attrs={'class': CONTROL, 'placeholder': 'Mínimo 8 caracteres'}),
        help_text='Al editar, déjala vacía para mantener la contraseña actual.',
    )

    class Meta:
        model = Usuario
        fields = ['nombre', 'apellido', 'email', 'password', 'id_rol', 'estado']
        labels = {'id_rol': 'Rol', 'estado': 'Activo'}
        widgets = {
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Ana'}),
            'apellido': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Pérez'}),
            'email': forms.EmailInput(attrs={'class': CONTROL, 'placeholder': 'nombre@empresa.cl'}),
            'id_rol': forms.Select(attrs={'class': SELECT}),
            'estado': forms.CheckboxInput(attrs={'class': CHECK}),
        }

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not password and not self.instance.pk:
            raise forms.ValidationError('La contraseña es obligatoria al crear un usuario.')
        if password and len(password) < 8:
            raise forms.ValidationError('La contraseña debe tener al menos 8 caracteres.')
        return password

    def save(self, commit=True):
        usuario = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            usuario.password = make_password(password)
        else:
            # Edición sin nueva contraseña: recuperamos la que ya estaba guardada
            usuario.password = Usuario.objects.get(pk=usuario.pk).password
        if commit:
            usuario.save()
        return usuario


class ConductorForm(forms.ModelForm):
    class Meta:
        model = Conductor
        fields = ['nombre', 'apellido', 'rut', 'numero_licencia', 'tipo_licencia',
                  'fecha_vencimiento_licencia', 'estado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Juan'}),
            'apellido': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Rojas'}),
            'rut': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: 12.345.678-9'}),
            'numero_licencia': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'N° de licencia'}),
            'tipo_licencia': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: A3'}),
            'fecha_vencimiento_licencia': forms.DateInput(format='%Y-%m-%d',
                                                          attrs={'class': CONTROL, 'type': 'date'}),
            'estado': forms.Select(attrs={'class': SELECT}),
        }


class RutaForm(forms.ModelForm):
    class Meta:
        model = Ruta
        fields = ['nombre', 'origen', 'destino', 'distancia_km', 'duracion_estimada', 'estado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Temuco - Villarrica'}),
            'origen': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ciudad o terminal de origen'}),
            'destino': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ciudad o terminal de destino'}),
            'distancia_km': forms.NumberInput(attrs={'class': CONTROL, 'step': '0.01', 'min': 0,
                                                     'placeholder': 'Ej: 85.5'}),
            'duracion_estimada': forms.NumberInput(attrs={'class': CONTROL, 'min': 1,
                                                          'placeholder': 'Minutos'}),
            'estado': forms.Select(attrs={'class': SELECT}),
        }


class ParadaForm(forms.ModelForm):
    class Meta:
        model = Parada
        fields = ['id_ruta', 'nombre', 'ubicacion', 'orden', 'hora_estimada']
        labels = {'id_ruta': 'Ruta'}
        widgets = {
            'id_ruta': forms.Select(attrs={'class': SELECT}),
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Plaza de Armas'}),
            'ubicacion': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Dirección o referencia'}),
            'orden': forms.NumberInput(attrs={'class': CONTROL, 'min': 1, 'placeholder': '1, 2, 3...'}),
            'hora_estimada': forms.TimeInput(format='%H:%M', attrs={'class': CONTROL, 'type': 'time'}),
        }


class EstadoViajeForm(forms.ModelForm):
    class Meta:
        model = EstadoViaje
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: EN_CURSO'}),
            'descripcion': forms.Textarea(attrs={'class': CONTROL, 'rows': 2,
                                                 'placeholder': 'Qué significa este estado'}),
        }


class ViajeForm(forms.ModelForm):
    class Meta:
        model = Viaje
        fields = ['id_ruta', 'id_conductor', 'id_vehiculo', 'id_estado', 'fecha_viaje',
                  'hora_salida_programada', 'hora_salida_real',
                  'hora_llegada_programada', 'hora_llegada_real', 'observaciones']
        labels = {'id_ruta': 'Ruta', 'id_conductor': 'Conductor',
                  'id_vehiculo': 'Vehículo', 'id_estado': 'Estado'}
        widgets = {
            'id_ruta': forms.Select(attrs={'class': SELECT}),
            'id_conductor': forms.Select(attrs={'class': SELECT}),
            'id_vehiculo': forms.Select(attrs={'class': SELECT}),
            'id_estado': forms.Select(attrs={'class': SELECT}),
            'fecha_viaje': forms.DateInput(format='%Y-%m-%d', attrs={'class': CONTROL, 'type': 'date'}),
            'hora_salida_programada': forms.TimeInput(format='%H:%M', attrs={'class': CONTROL, 'type': 'time'}),
            'hora_salida_real': forms.TimeInput(format='%H:%M', attrs={'class': CONTROL, 'type': 'time'}),
            'hora_llegada_programada': forms.TimeInput(format='%H:%M', attrs={'class': CONTROL, 'type': 'time'}),
            'hora_llegada_real': forms.TimeInput(format='%H:%M', attrs={'class': CONTROL, 'type': 'time'}),
            'observaciones': forms.Textarea(attrs={'class': CONTROL, 'rows': 3,
                                                   'placeholder': 'Notas del viaje (opcional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo se pueden asignar vehículos habilitados (eliminado lógico).
        # Al editar, se mantiene visible el vehículo ya asignado aunque esté deshabilitado.
        vehiculos = Vehiculo.objects.filter(habilitado=True)
        if self.instance.pk:
            vehiculos = vehiculos | Vehiculo.objects.filter(pk=self.instance.id_vehiculo_id)
        self.fields['id_vehiculo'].queryset = vehiculos.distinct()


class EventoForm(forms.ModelForm):
    # fecha_hora no aparece: se llena sola al crear (auto_now_add)
    class Meta:
        model = Evento
        fields = ['id_viaje', 'id_usuario', 'tipo_evento', 'descripcion',
                  'estado_anterior', 'estado_nuevo']
        labels = {'id_viaje': 'Viaje', 'id_usuario': 'Usuario'}
        widgets = {
            'id_viaje': forms.Select(attrs={'class': SELECT}),
            'id_usuario': forms.Select(attrs={'class': SELECT}),
            'tipo_evento': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: SALIDA, LLEGADA, DESVÍO'}),
            'descripcion': forms.Textarea(attrs={'class': CONTROL, 'rows': 3,
                                                 'placeholder': 'Detalle de lo ocurrido'}),
            'estado_anterior': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: PROGRAMADO'}),
            'estado_nuevo': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: EN_CURSO'}),
        }


class IncidenciaForm(forms.ModelForm):
    # fecha_hora no aparece: se llena sola al crear (auto_now_add)
    class Meta:
        model = Incidencia
        fields = ['id_viaje', 'id_usuario', 'tipo', 'descripcion', 'gravedad', 'estado']
        labels = {'id_viaje': 'Viaje', 'id_usuario': 'Usuario'}
        widgets = {
            'id_viaje': forms.Select(attrs={'class': SELECT}),
            'id_usuario': forms.Select(attrs={'class': SELECT}),
            'tipo': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Pinchazo, Accidente, Retraso'}),
            'descripcion': forms.Textarea(attrs={'class': CONTROL, 'rows': 3,
                                                 'placeholder': 'Describe la incidencia'}),
            'gravedad': forms.Select(attrs={'class': SELECT}),
            'estado': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: ABIERTA, CERRADA'}),
        }


# ============================================================
# GRUPOS Y PERMISOS
# ============================================================
# ModelForm del modelo Group de Django (aplicación integrada "auth").
# Group ya trae los campos "name" y "permissions". Los usuarios NO son un
# campo de Group: se relacionan con él mediante la relación inversa user_set,
# por eso "usuarios" se declara como un campo propio del formulario.

ACCIONES_PERMISO = {'view': 'ver', 'add': 'agregar', 'change': 'modificar', 'delete': 'eliminar'}


class CasillasPermisos(forms.ModelMultipleChoiceField):
    """Muestra cada permiso en español ("Conductor: agregar") en vez de
    "gestion_transporte | conductor | Can add conductor"."""

    def label_from_instance(self, permiso):
        accion = permiso.codename.split('_', 1)[0]
        modelo = permiso.content_type.model_class()
        nombre = modelo._meta.verbose_name.capitalize() if modelo else permiso.content_type.model
        return f'{nombre}: {ACCIONES_PERMISO.get(accion, accion)}'


def permisos_disponibles():
    """Permisos que se ofrecen en la pantalla: los de esta aplicación y los de
    grupos. Ordenados por modelo y luego ver, agregar, modificar, eliminar."""
    orden_accion = Case(
        *[When(codename__startswith=f'{a}_', then=Value(i)) for i, a in enumerate(ACCIONES_PERMISO)],
        default=Value(9),
    )
    return (
        Permission.objects
        .filter(Q(content_type__app_label='gestion_transporte') |
                Q(content_type__app_label='auth', content_type__model='group'))
        .select_related('content_type')
        .annotate(orden_accion=orden_accion)
        .order_by('content_type__model', 'orden_accion')
    )


class FormularioGrupo(forms.ModelForm):
    permissions = CasillasPermisos(
        queryset=Permission.objects.none(),   # se asigna en __init__
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': CHECK}),
        label='Permisos',
    )
    # El usuario del sistema es MiUsuario (AUTH_USER_MODEL), no auth.User:
    # get_user_model() devuelve siempre el modelo configurado.
    usuarios = forms.ModelMultipleChoiceField(
        queryset=get_user_model().objects.order_by('username'),
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': CHECK}),
        label='Usuarios del grupo',
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        labels = {'name': 'Nombre del grupo'}
        widgets = {
            'name': forms.TextInput(attrs={'class': CONTROL, 'placeholder': 'Ej: Operadores'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['permissions'].queryset = permisos_disponibles()
        # Al editar, marcamos los usuarios que ya pertenecen al grupo
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    def save(self, commit=True):
        grupo = super().save(commit=commit)
        if commit:
            # Reemplaza los miembros del grupo por los marcados en el formulario
            grupo.user_set.set(self.cleaned_data['usuarios'])
        return grupo
