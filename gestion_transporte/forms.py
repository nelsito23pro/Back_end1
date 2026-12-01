from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import MiUsuario, Vehiculo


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
