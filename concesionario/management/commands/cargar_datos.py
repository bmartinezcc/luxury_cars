from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from concesionario.models import Cliente, Historial, Marca, OrdenTaller, Perfil, Vehiculo, Venta


class Command(BaseCommand):
    help = "Carga datos de prueba"

    def handle(self, *args, **options):
        Historial.objects.all().delete()
        Venta.objects.all().delete()
        OrdenTaller.objects.all().delete()
        Vehiculo.objects.all().delete()
        Cliente.objects.all().delete()
        Marca.objects.all().delete()
        User.objects.all().delete()

        admin = User.objects.create_superuser("admin", "admin@luxurycars.cl", "Luxury2026!")
        Perfil.objects.create(usuario=admin, rol="ADMIN")
        usuarios = {}
        for nombre, rol in [("vendedor1", "VENDEDOR"), ("vendedor2", "VENDEDOR"), ("mecanico1", "MECANICO"), ("mecanico2", "MECANICO")]:
            usuario = User.objects.create_user(nombre, f"{nombre}@luxurycars.cl", "Luxury2026!")
            Perfil.objects.create(usuario=usuario, rol=rol)
            usuarios[nombre] = usuario

        marcas = {}
        for nombre, pais, logo in [
            ("Ferrari", "Italia", "https://cdn.simpleicons.org/ferrari"),
            ("Lamborghini", "Italia", "https://cdn.simpleicons.org/lamborghini"),
            ("Porsche", "Alemania", "https://cdn.simpleicons.org/porsche"),
            ("Mercedes-Benz", "Alemania", "https://commons.wikimedia.org/wiki/Special:FilePath/Mercedes-Benz_Star_2022.svg?width=300"),
            ("BMW", "Alemania", "https://cdn.simpleicons.org/bmw"),
            ("Rolls-Royce", "Reino Unido", "https://cdn.simpleicons.org/rollsroyce"),
            ("Bentley", "Reino Unido", "https://cdn.simpleicons.org/bentley"),
            ("Aston Martin", "Reino Unido", "https://cdn.simpleicons.org/astonmartin"),
        ]:
            marcas[nombre] = Marca.objects.create(nombre=nombre, pais=pais, logo_url=logo)

        imagen = "https://commons.wikimedia.org/wiki/Special:FilePath/{}?width=800"
        vehiculos = []
        for marca, modelo, anio, color, km, precio, foto in [
            ("Ferrari", "296 GTB", 2024, "Rojo", 3200, 389000000, "2022_Ferrari_296_GTB_1.jpg"),
            ("Ferrari", "Roma", 2023, "Azul", 8500, 279000000, "2021_Ferrari_Roma_1.jpg"),
            ("Lamborghini", "Huracán EVO", 2022, "Naranjo", 12000, 330000000, "2022_Lamborghini_Huracan_EVO_Orange.jpg"),
            ("Lamborghini", "Urus S", 2024, "Negro", 1500, 315000000, "2023_Lamborghini_Urus_S_1.jpg"),
            ("Porsche", "911 Carrera S", 2025, "Gris", 0, 185000000, "2020_Porsche_911_992_Carrera_S.jpg"),
            ("Porsche", "Taycan Turbo", 2023, "Blanco", 9800, 172000000, "Porsche_Taycan_Turbo_Classic-Gala_2022_1X7A0360.jpg"),
            ("Mercedes-Benz", "AMG G 63", 2024, "Negro", 4500, 229000000, "Mercedes-AMG_G_63_%28W464%29_front.jpg"),
            ("Mercedes-Benz", "Clase S 580", 2023, "Plateado", 15000, 159000000, "Mercedes-Benz_W223_1X7A7340.jpg"),
            ("BMW", "M8 Competition", 2023, "Azul", 11000, 145000000, "BMW_F92_M8_Competition_xDrive_Barcelona_Blue_Metallic.jpg"),
            ("Rolls-Royce", "Ghost", 2023, "Azul", 6000, 520000000, "Rolls-Royce_Ghost_II_IAA_2021_1X7A0005.jpg"),
            ("Rolls-Royce", "Cullinan", 2024, "Blanco", 2500, 610000000, "2019_Rolls-Royce_Cullinan_in_Arctic_White%2C_front_left.jpg"),
            ("Bentley", "Continental GT", 2023, "Azul", 7200, 299000000, "Bentley_Continental_GT_%283rd_gen.%29_Azure_1X7A6807.jpg"),
            ("Aston Martin", "DB12", 2024, "Plateado", 1800, 289000000, "Aston_Martin_DB12_1X7A1921.jpg"),
        ]:
            vehiculos.append(Vehiculo.objects.create(
                marca=marcas[marca], modelo=modelo, anio=anio, color=color, kilometraje=km, precio=precio,
                imagen_url=imagen.format(foto),
            ))

        clientes = []
        for rut, nombre, email, telefono in [
            ("15234876-2", "Ignacio Valenzuela", "ignacio@correo.cl", "+56987654321"),
            ("17654321-6", "Francisca Contreras", "francisca@correo.cl", "+56976543210"),
            ("12345678-5", "Rodrigo Sepúlveda", "rodrigo@correo.cl", "+56965432109"),
            ("16789012-3", "Valentina Morales", "valentina@correo.cl", "+56954321098"),
            ("14567890-1", "Matías Herrera", "matias@correo.cl", "+56943210987"),
            ("18901234-7", "Josefa Navarro", "josefa@correo.cl", "+56932109876"),
        ]:
            clientes.append(Cliente.objects.create(rut=rut, nombre=nombre, email=email, telefono=telefono))

        for vehiculo, cliente, vendedor, estado, estado_auto in [
            (0, 0, "vendedor1", "ENTREGADA", "VENDIDO"),
            (2, 1, "vendedor2", "ENTREGADA", "VENDIDO"),
            (6, 2, "vendedor1", "PAGADA", "VENDIDO"),
            (9, 3, "vendedor2", "PAGADA", "VENDIDO"),
            (4, 4, "vendedor1", "RESERVADA", "RESERVADO"),
            (11, 5, "vendedor2", "COTIZACION", "DISPONIBLE"),
        ]:
            auto = vehiculos[vehiculo]
            auto.estado = estado_auto
            auto.save()
            Venta.objects.create(
                vehiculo=auto, cliente=clientes[cliente], vendedor=usuarios[vendedor],
                precio_final=int(auto.precio * 0.95), estado=estado,
            )

        for cliente, marca, modelo, patente, descripcion, mecanico, costo, estado in [
            (0, "Ferrari", "F8 Tributo", "RTJK21", "Mantención de los 20.000 km", "mecanico1", 2850000, "ENTREGADO"),
            (2, "Porsche", "Macan GTS", "PLHS45", "Cambio de pastillas de freno", "mecanico2", 1950000, "LISTO"),
            (4, "Mercedes-Benz", "AMG GT", "KXWP77", "Falla en el sistema eléctrico", "mecanico1", 980000, "REPARACION"),
            (1, "BMW", "M5", "LBCD88", "Ruido en la caja de cambios", "mecanico1", 0, "DIAGNOSTICO"),
            (3, "Lamborghini", "Urus", "HFGT32", "Rayón en la puerta trasera", "mecanico2", 0, "RECIBIDO"),
        ]:
            OrdenTaller.objects.create(
                cliente=clientes[cliente], marca=marcas[marca], modelo=modelo, patente=patente,
                descripcion=descripcion, mecanico=usuarios[mecanico], costo=costo, estado=estado,
            )

        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados correctamente."))
