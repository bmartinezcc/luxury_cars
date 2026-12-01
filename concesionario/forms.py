import re

from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Cliente, Marca, OrdenTaller, Vehiculo, Venta


class Bootstrap:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            if isinstance(campo.widget, forms.Select):
                campo.widget.attrs["class"] = "form-select"
            else:
                campo.widget.attrs["class"] = "form-control"


class MarcaForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = Marca
        fields = ["nombre", "pais", "logo_url"]


class VehiculoForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = Vehiculo
        fields = ["marca", "modelo", "anio", "color", "kilometraje", "precio", "imagen_url"]

    def clean_anio(self):
        anio = self.cleaned_data["anio"]
        if anio < 1950 or anio > timezone.now().year + 1:
            raise forms.ValidationError("Ingresa un año válido.")
        return anio

    def clean_precio(self):
        precio = self.cleaned_data["precio"]
        if precio < 10000000:
            raise forms.ValidationError("El precio mínimo es $10.000.000.")
        return precio


class ClienteForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["rut", "nombre", "email", "telefono"]

    def clean_rut(self):
        rut = self.cleaned_data["rut"].replace(".", "").upper()
        if not re.match(r"^\d{7,8}-[\dK]$", rut):
            raise forms.ValidationError("El RUT debe tener el formato 12345678-9.")
        if Cliente.objects.filter(rut=rut).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un cliente con ese RUT.")
        return rut

    def clean_telefono(self):
        telefono = self.cleaned_data["telefono"]
        if not re.match(r"^\+?\d{9,12}$", telefono):
            raise forms.ValidationError("Ingresa un teléfono válido, ej: +56912345678.")
        return telefono


class VentaForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = Venta
        fields = ["vehiculo", "cliente", "precio_final"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["vehiculo"].queryset = Vehiculo.objects.filter(estado="DISPONIBLE")

    def clean(self):
        datos = super().clean()
        vehiculo = datos.get("vehiculo")
        precio_final = datos.get("precio_final")
        if vehiculo and precio_final is not None and precio_final < vehiculo.precio * 0.9:
            self.add_error("precio_final", "El descuento máximo permitido es de 10%.")
        return datos


class OrdenTallerForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = OrdenTaller
        fields = ["cliente", "marca", "modelo", "patente", "descripcion", "mecanico", "costo"]
        widgets = {"descripcion": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["mecanico"].queryset = User.objects.filter(perfil__rol="MECANICO")

    def clean_patente(self):
        patente = self.cleaned_data["patente"].upper()
        if not re.match(r"^([A-Z]{4}\d{2}|[A-Z]{2}\d{4})$", patente):
            raise forms.ValidationError("La patente debe tener el formato ABCD12 o AB1234.")
        activa = OrdenTaller.objects.filter(patente=patente).exclude(estado="ENTREGADO")
        if activa.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Este vehículo ya tiene una orden activa en el taller.")
        return patente


class PerfilForm(Bootstrap, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]


class CambiarClaveForm(Bootstrap, PasswordChangeForm):
    pass
