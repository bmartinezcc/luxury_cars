import base64
import csv
import io

import qrcode
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    CambiarClaveForm, ClienteForm, MarcaForm, OrdenTallerForm, PerfilForm, VehiculoForm, VentaForm,
)
from .models import Cliente, Historial, Marca, OrdenTaller, Vehiculo, Venta


def obtener_rol(usuario):
    if usuario.is_superuser:
        return "ADMIN"
    if hasattr(usuario, "perfil"):
        return usuario.perfil.rol
    return None


def rol_requerido(*roles):
    def decorador(vista):
        @login_required
        def envoltura(request, *args, **kwargs):
            if obtener_rol(request.user) not in roles:
                messages.error(request, "No tienes permiso para entrar a esa página.")
                return redirect("dashboard")
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


def registrar(usuario, accion, descripcion):
    Historial.objects.create(usuario=usuario, accion=accion, descripcion=descripcion)


@login_required
def dashboard(request):
    vendidas = Venta.objects.filter(estado__in=["PAGADA", "ENTREGADA"])
    por_marca = vendidas.values("vehiculo__marca__nombre").annotate(total=Count("id"))
    grafico = {
        "marcas": [fila["vehiculo__marca__nombre"] for fila in por_marca],
        "totales": [fila["total"] for fila in por_marca],
    }
    contexto = {
        "disponibles": Vehiculo.objects.filter(estado="DISPONIBLE").count(),
        "ventas": vendidas.count(),
        "ingresos": vendidas.aggregate(total=Sum("precio_final"))["total"] or 0,
        "ordenes_activas": OrdenTaller.objects.exclude(estado="ENTREGADO").count(),
        "grafico": grafico,
        "actividad": Historial.objects.order_by("-fecha")[:5],
    }
    return render(request, "concesionario/dashboard.html", contexto)


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def lista_marcas(request):
    marcas = Marca.objects.all()
    return render(request, "concesionario/marcas.html", {"marcas": marcas, "rol": obtener_rol(request.user)})


@rol_requerido("ADMIN", "VENDEDOR")
def crear_marca(request):
    form = MarcaForm(request.POST or None)
    if form.is_valid():
        marca = form.save()
        registrar(request.user, "CREAR", f"Creó la marca {marca}")
        messages.success(request, "Marca creada correctamente.")
        return redirect("lista_marcas")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Nueva marca", "volver": "lista_marcas"})


@rol_requerido("ADMIN", "VENDEDOR")
def editar_marca(request, id):
    marca = get_object_or_404(Marca, id=id)
    form = MarcaForm(request.POST or None, instance=marca)
    if form.is_valid():
        form.save()
        registrar(request.user, "EDITAR", f"Modificó la marca {marca}")
        messages.success(request, "Marca modificada correctamente.")
        return redirect("lista_marcas")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar marca", "volver": "lista_marcas"})


@rol_requerido("ADMIN")
def eliminar_marca(request, id):
    marca = get_object_or_404(Marca, id=id)
    if request.method == "POST":
        try:
            marca.delete()
            registrar(request.user, "ELIMINAR", f"Eliminó la marca {marca}")
            messages.success(request, "Marca eliminada correctamente.")
        except ProtectedError:
            messages.error(request, "No se puede eliminar una marca que tiene vehículos u órdenes.")
        return redirect("lista_marcas")
    return render(request, "concesionario/eliminar.html", {"objeto": marca, "volver": "lista_marcas"})


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def lista_vehiculos(request):
    vehiculos = Vehiculo.objects.all().order_by("-fecha_ingreso")
    buscar = request.GET.get("buscar", "")
    marca = request.GET.get("marca", "")
    estado = request.GET.get("estado", "")
    orden = request.GET.get("orden", "")
    if buscar:
        vehiculos = vehiculos.filter(Q(modelo__icontains=buscar) | Q(marca__nombre__icontains=buscar))
    if marca:
        vehiculos = vehiculos.filter(marca_id=marca)
    if estado:
        vehiculos = vehiculos.filter(estado=estado)
    if orden == "menor":
        vehiculos = vehiculos.order_by("precio")
    elif orden == "mayor":
        vehiculos = vehiculos.order_by("-precio")

    pagina = Paginator(vehiculos, 6).get_page(request.GET.get("page"))
    filtros = request.GET.copy()
    filtros.pop("page", None)
    contexto = {
        "pagina": pagina,
        "filtros": filtros.urlencode(),
        "marcas": Marca.objects.all(),
        "estados": Vehiculo.ESTADOS,
        "buscar": buscar,
        "marca": marca,
        "estado": estado,
        "orden": orden,
        "rol": obtener_rol(request.user),
    }
    return render(request, "concesionario/vehiculos.html", contexto)


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def detalle_vehiculo(request, id):
    vehiculo = get_object_or_404(Vehiculo, id=id)
    url = request.build_absolute_uri(f"/ficha/{vehiculo.id}/")
    imagen = qrcode.make(url)
    buffer = io.BytesIO()
    imagen.save(buffer, format="PNG")
    qr = base64.b64encode(buffer.getvalue()).decode()
    return render(request, "concesionario/vehiculo_detalle.html", {"vehiculo": vehiculo, "qr": qr, "url": url, "rol": obtener_rol(request.user)})


def ficha_vehiculo(request, id):
    vehiculo = get_object_or_404(Vehiculo, id=id)
    return render(request, "concesionario/ficha.html", {"vehiculo": vehiculo})


@rol_requerido("ADMIN", "VENDEDOR")
def crear_vehiculo(request):
    form = VehiculoForm(request.POST or None)
    if form.is_valid():
        vehiculo = form.save()
        registrar(request.user, "CREAR", f"Registró el vehículo {vehiculo}")
        messages.success(request, "Vehículo registrado correctamente.")
        return redirect("lista_vehiculos")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Nuevo vehículo", "volver": "lista_vehiculos"})


@rol_requerido("ADMIN", "VENDEDOR")
def editar_vehiculo(request, id):
    vehiculo = get_object_or_404(Vehiculo, id=id)
    form = VehiculoForm(request.POST or None, instance=vehiculo)
    if form.is_valid():
        form.save()
        registrar(request.user, "EDITAR", f"Modificó el vehículo {vehiculo}")
        messages.success(request, "Vehículo modificado correctamente.")
        return redirect("lista_vehiculos")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar vehículo", "volver": "lista_vehiculos"})


@rol_requerido("ADMIN")
def eliminar_vehiculo(request, id):
    vehiculo = get_object_or_404(Vehiculo, id=id)
    if request.method == "POST":
        try:
            vehiculo.delete()
            registrar(request.user, "ELIMINAR", f"Eliminó el vehículo {vehiculo}")
            messages.success(request, "Vehículo eliminado correctamente.")
        except ProtectedError:
            messages.error(request, "No se puede eliminar un vehículo que tiene ventas.")
        return redirect("lista_vehiculos")
    return render(request, "concesionario/eliminar.html", {"objeto": vehiculo, "volver": "lista_vehiculos"})


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def lista_clientes(request):
    clientes = Cliente.objects.all().order_by("nombre")
    buscar = request.GET.get("buscar", "")
    if buscar:
        clientes = clientes.filter(Q(nombre__icontains=buscar) | Q(rut__icontains=buscar))
    return render(request, "concesionario/clientes.html", {"clientes": clientes, "buscar": buscar, "rol": obtener_rol(request.user)})


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def crear_cliente(request):
    form = ClienteForm(request.POST or None)
    if form.is_valid():
        cliente = form.save()
        registrar(request.user, "CREAR", f"Registró al cliente {cliente}")
        messages.success(request, "Cliente registrado correctamente.")
        return redirect("lista_clientes")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Nuevo cliente", "volver": "lista_clientes"})


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def editar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    form = ClienteForm(request.POST or None, instance=cliente)
    if form.is_valid():
        form.save()
        registrar(request.user, "EDITAR", f"Modificó al cliente {cliente}")
        messages.success(request, "Cliente modificado correctamente.")
        return redirect("lista_clientes")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar cliente", "volver": "lista_clientes"})


@rol_requerido("ADMIN")
def eliminar_cliente(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == "POST":
        try:
            cliente.delete()
            registrar(request.user, "ELIMINAR", f"Eliminó al cliente {cliente}")
            messages.success(request, "Cliente eliminado correctamente.")
        except ProtectedError:
            messages.error(request, "No se puede eliminar un cliente que tiene ventas u órdenes.")
        return redirect("lista_clientes")
    return render(request, "concesionario/eliminar.html", {"objeto": cliente, "volver": "lista_clientes"})


def ventas_del_usuario(usuario):
    if obtener_rol(usuario) == "ADMIN":
        return Venta.objects.all()
    return Venta.objects.filter(vendedor=usuario)


@rol_requerido("ADMIN", "VENDEDOR")
def lista_ventas(request):
    ventas = ventas_del_usuario(request.user).order_by("-fecha")
    estado = request.GET.get("estado", "")
    if estado:
        ventas = ventas.filter(estado=estado)
    return render(request, "concesionario/ventas.html", {"ventas": ventas, "estados": Venta.ESTADOS, "estado": estado, "rol": obtener_rol(request.user)})


@rol_requerido("ADMIN", "VENDEDOR")
def crear_venta(request):
    form = VentaForm(request.POST or None)
    if form.is_valid():
        venta = form.save(commit=False)
        venta.vendedor = request.user
        venta.save()
        registrar(request.user, "CREAR", f"Creó la cotización {venta.id} de {venta.vehiculo}")
        messages.success(request, "Cotización creada correctamente.")
        return redirect("lista_ventas")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Nueva cotización", "volver": "lista_ventas"})


@rol_requerido("ADMIN", "VENDEDOR")
def editar_venta(request, id):
    venta = get_object_or_404(ventas_del_usuario(request.user), id=id)
    if venta.estado != "COTIZACION":
        messages.error(request, "Solo se pueden modificar ventas en estado Cotización.")
        return redirect("lista_ventas")
    form = VentaForm(request.POST or None, instance=venta)
    if form.is_valid():
        form.save()
        registrar(request.user, "EDITAR", f"Modificó la venta {venta.id}")
        messages.success(request, "Venta modificada correctamente.")
        return redirect("lista_ventas")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar venta", "volver": "lista_ventas"})


@rol_requerido("ADMIN", "VENDEDOR")
def estado_venta(request, id):
    venta = get_object_or_404(ventas_del_usuario(request.user), id=id)
    nuevo = request.POST.get("estado")
    vehiculo = venta.vehiculo
    if nuevo not in Venta.SIGUIENTES[venta.estado]:
        messages.error(request, "Ese cambio de estado no está permitido.")
    elif nuevo == "RESERVADA" and vehiculo.estado != "DISPONIBLE":
        messages.error(request, "El vehículo ya está reservado o vendido.")
    else:
        if nuevo == "RESERVADA":
            vehiculo.estado = "RESERVADO"
        elif nuevo == "PAGADA":
            vehiculo.estado = "VENDIDO"
        elif nuevo == "ANULADA" and venta.estado == "RESERVADA":
            vehiculo.estado = "DISPONIBLE"
        vehiculo.save()
        venta.estado = nuevo
        venta.save()
        registrar(request.user, "ESTADO", f"Venta {venta.id} cambió a {venta.get_estado_display()}")
        messages.success(request, f"La venta {venta.id} cambió a {venta.get_estado_display()}.")
    return redirect("lista_ventas")


@rol_requerido("ADMIN")
def eliminar_venta(request, id):
    venta = get_object_or_404(Venta, id=id)
    if venta.estado not in ["COTIZACION", "ANULADA"]:
        messages.error(request, "Solo se pueden eliminar cotizaciones o ventas anuladas.")
        return redirect("lista_ventas")
    if request.method == "POST":
        venta.delete()
        registrar(request.user, "ELIMINAR", f"Eliminó la venta {id}")
        messages.success(request, "Venta eliminada correctamente.")
        return redirect("lista_ventas")
    return render(request, "concesionario/eliminar.html", {"objeto": venta, "volver": "lista_ventas"})


def ordenes_del_usuario(usuario):
    if obtener_rol(usuario) == "ADMIN":
        return OrdenTaller.objects.all()
    return OrdenTaller.objects.filter(mecanico=usuario)


@rol_requerido("ADMIN", "MECANICO")
def lista_ordenes(request):
    ordenes = ordenes_del_usuario(request.user).order_by("-fecha_ingreso")
    estado = request.GET.get("estado", "")
    if estado:
        ordenes = ordenes.filter(estado=estado)
    return render(request, "concesionario/ordenes.html", {"ordenes": ordenes, "estados": OrdenTaller.ESTADOS, "estado": estado, "rol": obtener_rol(request.user)})


@rol_requerido("ADMIN", "MECANICO")
def crear_orden(request):
    form = OrdenTallerForm(request.POST or None)
    if form.is_valid():
        orden = form.save()
        registrar(request.user, "CREAR", f"Creó la orden {orden.id} de la patente {orden.patente}")
        messages.success(request, "Orden creada correctamente.")
        return redirect("lista_ordenes")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Nueva orden de taller", "volver": "lista_ordenes"})


@rol_requerido("ADMIN", "MECANICO")
def editar_orden(request, id):
    orden = get_object_or_404(ordenes_del_usuario(request.user), id=id)
    form = OrdenTallerForm(request.POST or None, instance=orden)
    if form.is_valid():
        form.save()
        registrar(request.user, "EDITAR", f"Modificó la orden {orden.id}")
        messages.success(request, "Orden modificada correctamente.")
        return redirect("lista_ordenes")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar orden de taller", "volver": "lista_ordenes"})


@rol_requerido("ADMIN", "MECANICO")
def estado_orden(request, id):
    orden = get_object_or_404(ordenes_del_usuario(request.user), id=id)
    nuevo = request.POST.get("estado")
    if nuevo not in OrdenTaller.SIGUIENTES[orden.estado]:
        messages.error(request, "Ese cambio de estado no está permitido.")
    elif nuevo == "LISTO" and orden.costo == 0:
        messages.error(request, "Debes ingresar el costo antes de marcar la orden como lista.")
    else:
        orden.estado = nuevo
        orden.save()
        registrar(request.user, "ESTADO", f"Orden {orden.id} cambió a {orden.get_estado_display()}")
        messages.success(request, f"La orden {orden.id} cambió a {orden.get_estado_display()}.")
    return redirect("lista_ordenes")


@rol_requerido("ADMIN")
def eliminar_orden(request, id):
    orden = get_object_or_404(OrdenTaller, id=id)
    if request.method == "POST":
        orden.delete()
        registrar(request.user, "ELIMINAR", f"Eliminó la orden {id}")
        messages.success(request, "Orden eliminada correctamente.")
        return redirect("lista_ordenes")
    return render(request, "concesionario/eliminar.html", {"objeto": orden, "volver": "lista_ordenes"})


def filtrar_reporte(request):
    ventas = ventas_del_usuario(request.user).order_by("fecha")
    desde = request.GET.get("desde", "")
    hasta = request.GET.get("hasta", "")
    estado = request.GET.get("estado", "")
    if desde:
        ventas = ventas.filter(fecha__date__gte=desde)
    if hasta:
        ventas = ventas.filter(fecha__date__lte=hasta)
    if estado:
        ventas = ventas.filter(estado=estado)
    return ventas


@rol_requerido("ADMIN", "VENDEDOR")
def reporte_ventas(request):
    ventas = filtrar_reporte(request)
    contexto = {
        "ventas": ventas,
        "total": ventas.aggregate(total=Sum("precio_final"))["total"] or 0,
        "estados": Venta.ESTADOS,
        "desde": request.GET.get("desde", ""),
        "hasta": request.GET.get("hasta", ""),
        "estado": request.GET.get("estado", ""),
        "filtros": request.GET.urlencode(),
    }
    return render(request, "concesionario/reporte.html", contexto)


@rol_requerido("ADMIN", "VENDEDOR")
def exportar_csv(request):
    ventas = filtrar_reporte(request)
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="reporte_ventas.csv"'
    respuesta.write("﻿")
    escritor = csv.writer(respuesta, delimiter=";")
    escritor.writerow(["N°", "Fecha", "Vehículo", "Cliente", "Vendedor", "Estado", "Precio final"])
    for venta in ventas:
        escritor.writerow([
            venta.id, timezone.localtime(venta.fecha).strftime("%d-%m-%Y"), venta.vehiculo, venta.cliente,
            venta.vendedor.username, venta.get_estado_display(), venta.precio_final,
        ])
    return respuesta


@rol_requerido("ADMIN", "VENDEDOR", "MECANICO")
def historial(request):
    registros = Historial.objects.all().order_by("-fecha")
    if obtener_rol(request.user) != "ADMIN":
        registros = registros.filter(usuario=request.user)
    accion = request.GET.get("accion", "")
    if accion:
        registros = registros.filter(accion=accion)
    return render(request, "concesionario/historial.html", {"registros": registros, "acciones": Historial.ACCIONES, "accion": accion})


@login_required
def perfil(request):
    return render(request, "concesionario/perfil.html")


@login_required
def editar_perfil(request):
    form = PerfilForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Datos actualizados correctamente.")
        return redirect("perfil")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Editar mis datos", "volver": "perfil"})


@login_required
def cambiar_clave(request):
    form = CambiarClaveForm(request.user, request.POST or None)
    if form.is_valid():
        usuario = form.save()
        update_session_auth_hash(request, usuario)
        messages.success(request, "Contraseña cambiada correctamente.")
        return redirect("perfil")
    return render(request, "concesionario/formulario.html", {"form": form, "titulo": "Cambiar contraseña", "volver": "perfil"})
