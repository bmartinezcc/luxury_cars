from django.contrib.auth import views as auth_views
from django.urls import path

from . import api, views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", auth_views.LoginView.as_view(template_name="concesionario/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("marcas/", views.lista_marcas, name="lista_marcas"),
    path("marcas/nueva/", views.crear_marca, name="crear_marca"),
    path("marcas/editar/<int:id>/", views.editar_marca, name="editar_marca"),
    path("marcas/eliminar/<int:id>/", views.eliminar_marca, name="eliminar_marca"),

    path("vehiculos/", views.lista_vehiculos, name="lista_vehiculos"),
    path("vehiculos/nuevo/", views.crear_vehiculo, name="crear_vehiculo"),
    path("vehiculos/<int:id>/", views.detalle_vehiculo, name="detalle_vehiculo"),
    path("vehiculos/editar/<int:id>/", views.editar_vehiculo, name="editar_vehiculo"),
    path("vehiculos/eliminar/<int:id>/", views.eliminar_vehiculo, name="eliminar_vehiculo"),
    path("ficha/<int:id>/", views.ficha_vehiculo, name="ficha_vehiculo"),

    path("clientes/", views.lista_clientes, name="lista_clientes"),
    path("clientes/nuevo/", views.crear_cliente, name="crear_cliente"),
    path("clientes/editar/<int:id>/", views.editar_cliente, name="editar_cliente"),
    path("clientes/eliminar/<int:id>/", views.eliminar_cliente, name="eliminar_cliente"),

    path("ventas/", views.lista_ventas, name="lista_ventas"),
    path("ventas/nueva/", views.crear_venta, name="crear_venta"),
    path("ventas/editar/<int:id>/", views.editar_venta, name="editar_venta"),
    path("ventas/estado/<int:id>/", views.estado_venta, name="estado_venta"),
    path("ventas/eliminar/<int:id>/", views.eliminar_venta, name="eliminar_venta"),

    path("taller/", views.lista_ordenes, name="lista_ordenes"),
    path("taller/nueva/", views.crear_orden, name="crear_orden"),
    path("taller/editar/<int:id>/", views.editar_orden, name="editar_orden"),
    path("taller/estado/<int:id>/", views.estado_orden, name="estado_orden"),
    path("taller/eliminar/<int:id>/", views.eliminar_orden, name="eliminar_orden"),

    path("reporte/", views.reporte_ventas, name="reporte_ventas"),
    path("reporte/csv/", views.exportar_csv, name="exportar_csv"),
    path("historial/", views.historial, name="historial"),

    path("perfil/", views.perfil, name="perfil"),
    path("perfil/editar/", views.editar_perfil, name="editar_perfil"),
    path("perfil/clave/", views.cambiar_clave, name="cambiar_clave"),

    path("api/vehiculos/", api.VehiculoApi.as_view(), name="api_vehiculos"),
]
