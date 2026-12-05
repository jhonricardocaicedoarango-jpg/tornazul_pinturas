from django import forms

from clientes.models import Cliente
from tornazul.models import producto as Producto


class VentaForm(forms.Form):
    cliente = forms.ModelChoiceField(
        label='cliente',
        queryset=Cliente.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='Seleccione un cliente',
    )
    producto = forms.ModelChoiceField(
        label='producto',
        queryset=Producto.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='Seleccione un producto',
    )
    cantidad = forms.IntegerField(
        label='cantidad',
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente'].queryset = Cliente.objects.order_by('nombre')
        self.fields['producto'].queryset = Producto.objects.filter(cantidad__gt=0).order_by('nombre')
