"""
Validación de formularios (formato de los datos).

Las reglas de negocio (nombres repetidos, borrado con dependencias) las valida
la capa de servicios, por eso validate_unique queda desactivado aquí.
"""
from django import forms

from .models import Categoria, Pais
from .services import CategoriaService, PaisService


class FormularioBootstrap(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            clase = 'form-check-input' if isinstance(campo.widget, forms.CheckboxInput) else 'form-control'
            campo.widget.attrs.setdefault('class', clase)

    def add_error(self, field, error):
        # Marca en rojo (clase Bootstrap is-invalid) el campo que tiene error,
        # venga de la validación del formulario o de la capa de servicios.
        super().add_error(field, error)
        if field in self.fields:
            widget = self.fields[field].widget
            if 'is-invalid' not in widget.attrs.get('class', ''):
                widget.attrs['class'] = widget.attrs.get('class', '') + ' is-invalid'

    def validate_unique(self):
        pass  # lo valida el servicio, sin distinguir mayúsculas


class CategoriaForm(FormularioBootstrap):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'minlength': 3, 'placeholder': 'Ej: Pinturas para exteriores'}),
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if len(nombre) < 3:
            raise forms.ValidationError('El nombre debe tener al menos 3 caracteres.')
        if nombre.isdigit():
            raise forms.ValidationError('El nombre no puede ser solo números.')
        return nombre


class PaisForm(FormularioBootstrap):
    class Meta:
        model = Pais
        fields = ['nombre', 'codigo_iso', 'indicativo', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'minlength': 3, 'placeholder': 'Ej: Colombia'}),
            'codigo_iso': forms.TextInput(attrs={'maxlength': 2, 'pattern': '[A-Za-z]{2}',
                                                 'placeholder': 'CO', 'data-mayusculas': ''}),
            'indicativo': forms.TextInput(attrs={'pattern': r'\+\d{1,4}', 'placeholder': '+57'}),
        }

    def clean_codigo_iso(self):
        return self.cleaned_data['codigo_iso'].strip().upper()

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        if any(caracter.isdigit() for caracter in nombre):
            raise forms.ValidationError('El nombre del país no puede contener números.')
        return nombre


# ---- Campos listos para los formularios de OTROS módulos ----
# Ej. en el ProductoForm:  categoria = CategoriaChoiceField()
class CategoriaChoiceField(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        kwargs.setdefault('empty_label', 'Seleccione una categoría')
        super().__init__(queryset=CategoriaService().repository.listar(solo_activos=True), **kwargs)


class PaisChoiceField(forms.ModelChoiceField):
    def __init__(self, **kwargs):
        kwargs.setdefault('empty_label', 'Seleccione un país')
        super().__init__(queryset=PaisService().repository.listar(solo_activos=True), **kwargs)
