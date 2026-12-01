from django.contrib.auth.models import User
from django.db import models


class Perfil(models.Model):
    ROLES = [
        ("ADMIN", "Administrador"),
        ("VENDEDOR", "Vendedor"),
        ("MECANICO", "Mecánico"),
    ]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    rol = models.CharField(max_length=10, choices=ROLES)
    telefono = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.get_rol_display()}"


class Marca(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    pais = models.CharField("país", max_length=50)
    logo_url = models.URLField("URL del logo", blank=True)

    def __str__(self):
        return self.nombre


class Vehiculo(models.Model):
    ESTADOS = [
        ("DISPONIBLE", "Disponible"),
        ("RESERVADO", "Reservado"),
        ("VENDIDO", "Vendido"),
    ]
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT)
    modelo = models.CharField(max_length=80)
    anio = models.PositiveIntegerField("año")
    color = models.CharField(max_length=40)
    kilometraje = models.PositiveIntegerField(default=0)
    precio = models.PositiveIntegerField()
    imagen_url = models.URLField("URL de la imagen", max_length=300, blank=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default="DISPONIBLE")
    fecha_ingreso = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.marca} {self.modelo} {self.anio}"


class Cliente(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telefono = models.CharField("teléfono", max_length=15)

    def __str__(self):
        return self.nombre


class Venta(models.Model):
    ESTADOS = [
        ("COTIZACION", "Cotización"),
        ("RESERVADA", "Reservada"),
        ("PAGADA", "Pagada"),
        ("ENTREGADA", "Entregada"),
        ("ANULADA", "Anulada"),
    ]
    SIGUIENTES = {
        "COTIZACION": ["RESERVADA", "ANULADA"],
        "RESERVADA": ["PAGADA", "ANULADA"],
        "PAGADA": ["ENTREGADA"],
        "ENTREGADA": [],
        "ANULADA": [],
    }
    vehiculo = models.ForeignKey(Vehiculo, on_delete=models.PROTECT)
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    vendedor = models.ForeignKey(User, on_delete=models.PROTECT)
    precio_final = models.PositiveIntegerField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default="COTIZACION")
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Venta {self.id} - {self.vehiculo}"

    def estados_siguientes(self):
        nombres = dict(self.ESTADOS)
        return [(e, nombres[e]) for e in self.SIGUIENTES[self.estado]]


class OrdenTaller(models.Model):
    ESTADOS = [
        ("RECIBIDO", "Recibido"),
        ("DIAGNOSTICO", "En diagnóstico"),
        ("REPARACION", "En reparación"),
        ("LISTO", "Listo para entrega"),
        ("ENTREGADO", "Entregado"),
    ]
    SIGUIENTES = {
        "RECIBIDO": ["DIAGNOSTICO"],
        "DIAGNOSTICO": ["REPARACION"],
        "REPARACION": ["LISTO"],
        "LISTO": ["ENTREGADO"],
        "ENTREGADO": [],
    }
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    marca = models.ForeignKey(Marca, on_delete=models.PROTECT)
    modelo = models.CharField(max_length=80)
    patente = models.CharField(max_length=6)
    descripcion = models.TextField("descripción")
    mecanico = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="mecánico")
    costo = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=12, choices=ESTADOS, default="RECIBIDO")
    fecha_ingreso = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Orden {self.id} - {self.patente}"

    def estados_siguientes(self):
        nombres = dict(self.ESTADOS)
        return [(e, nombres[e]) for e in self.SIGUIENTES[self.estado]]


class Historial(models.Model):
    ACCIONES = [
        ("CREAR", "Creación"),
        ("EDITAR", "Modificación"),
        ("ELIMINAR", "Eliminación"),
        ("ESTADO", "Cambio de estado"),
        ("API", "Registro por API"),
    ]
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    accion = models.CharField(max_length=10, choices=ACCIONES)
    descripcion = models.CharField(max_length=200)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.descripcion
