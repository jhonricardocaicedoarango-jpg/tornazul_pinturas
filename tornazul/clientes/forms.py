from django import forms

from .models import Cliente


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'documento', 'telefono', 'email', 'direccion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'name'}),
            'documento': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'tel'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'street-address'}),
        }

    def clean_nombre(self):
        nombre = ' '.join(self.cleaned_data['nombre'].split())
        if len(nombre) < 3 or nombre.isdigit():
            raise forms.ValidationError('Escriba un nombre válido de al menos 3 caracteres.')
        return nombre

    def clean_documento(self):
        documento = self.cleaned_data['documento'].strip()
        if not documento:
            raise forms.ValidationError('El documento es obligatorio.')
        return documento
