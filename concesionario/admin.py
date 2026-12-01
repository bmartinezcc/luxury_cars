from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Cliente, Historial, Marca, OrdenTaller, Perfil, Vehiculo, Venta


class PerfilInline(admin.StackedInline):
    model = Perfil


class UsuarioAdmin(UserAdmin):
    inlines = [PerfilInline]


admin.site.unregister(User)
admin.site.register(User, UsuarioAdmin)
admin.site.register(Marca)
admin.site.register(Vehiculo)
admin.site.register(Cliente)
admin.site.register(Venta)
admin.site.register(OrdenTaller)
admin.site.register(Historial)
