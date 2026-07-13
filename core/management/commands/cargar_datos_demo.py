from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Perfil, Categoria, Producto, Proveedor


class Command(BaseCommand):
    help = 'Carga usuarios, categorias y productos de prueba para Ferreteria Lupe'

    def handle(self, *args, **options):
        # Admin
        admin, creado = User.objects.get_or_create(username='admin', defaults={'email': 'admin@ferreterialupe.com'})
        if creado:
            admin.set_password('admin1234')
            admin.is_staff = True
            admin.is_superuser = True
            admin.save()
        admin.perfil.rol = Perfil.ROL_ADMIN
        admin.perfil.save()

        # Vendedor
        vendedor, creado = User.objects.get_or_create(username='vendedor1', defaults={'email': 'vendedor@ferreterialupe.com'})
        if creado:
            vendedor.set_password('vendedor1234')
            vendedor.save()
        vendedor.perfil.rol = Perfil.ROL_VENDEDOR
        vendedor.perfil.save()

        # Cliente
        cliente, creado = User.objects.get_or_create(username='cliente1', defaults={'email': 'cliente@ferreterialupe.com'})
        if creado:
            cliente.set_password('cliente1234')
            cliente.save()

        # Categorias tipicas de una ferreteria
        herramientas, _ = Categoria.objects.get_or_create(nombre='Herramientas manuales', defaults={'descripcion': 'Martillos, destornilladores, llaves, etc.'})
        electricidad, _ = Categoria.objects.get_or_create(nombre='Electricidad', defaults={'descripcion': 'Cables, focos, interruptores, tomacorrientes'})
        pintura, _ = Categoria.objects.get_or_create(nombre='Pinturas y acabados', defaults={'descripcion': 'Pinturas, brochas, thinner'})
        construccion, _ = Categoria.objects.get_or_create(nombre='Materiales de construcción', defaults={'descripcion': 'Cemento, clavos, tornillos, tuberías'})

        productos = [
            (herramientas, 'Martillo de uña 16 oz', 28.00, 30),
            (herramientas, 'Juego de destornilladores (6 pzas)', 22.50, 25),
            (herramientas, 'Llave stilson 12"', 45.00, 12),
            (herramientas, 'Wincha 5m', 15.00, 40),
            (electricidad, 'Cable eléctrico THW 12 AWG (metro)', 2.50, 300),
            (electricidad, 'Foco LED 9W', 8.00, 100),
            (electricidad, 'Interruptor simple', 6.50, 60),
            (electricidad, 'Tomacorriente doble', 9.00, 50),
            (pintura, 'Pintura látex blanco (galón)', 55.00, 20),
            (pintura, 'Brocha 3 pulgadas', 7.00, 45),
            (pintura, 'Thinner (litro)', 12.00, 35),
            (construccion, 'Cemento Sol (bolsa 42.5kg)', 32.00, 60),
            (construccion, 'Clavos 3" (kg)', 6.00, 80),
            (construccion, 'Tornillos autorroscantes (caja x100)', 14.00, 40),
            (construccion, 'Tubo PVC 1/2" (unidad 5m)', 11.50, 55),
        ]
        for cat, nombre, precio, stock in productos:
            Producto.objects.get_or_create(nombre=nombre, defaults={
                'categoria': cat, 'precio': precio, 'stock': stock,
                'descripcion': f'{nombre} - producto disponible en Ferretería Lupe.'
            })

        # Proveedores de ejemplo (módulo de inventario, solo Administrador)
        proveedores = [
            ('Distribuidora Ferretera del Norte', '20123456789', 'Carlos Ramírez', '987654321', 'ventas@ferreteranorte.pe'),
            ('Importaciones Acero Perú', '20456789123', 'Lucía Torres', '956123478', 'contacto@aceroperu.pe'),
            ('Pinturas y Acabados S.A.C.', '20789123456', 'Jorge Medina', '945678123', 'pedidos@pinturasyacabados.pe'),
        ]
        for nombre, ruc, contacto, telefono, email in proveedores:
            Proveedor.objects.get_or_create(nombre=nombre, defaults={
                'ruc': ruc, 'contacto': contacto, 'telefono': telefono, 'email': email,
                'direccion': 'Lima, Perú',
            })

        self.stdout.write(self.style.SUCCESS(
            'Datos demo de Ferretería Lupe cargados:\n'
            '  admin / admin1234 (Administrador)\n'
            '  vendedor1 / vendedor1234 (Vendedor)\n'
            '  cliente1 / cliente1234 (Cliente)\n'
            '  4 categorías y 15 productos de ferretería creados.\n'
            '  3 proveedores de ejemplo creados (módulo de inventario).'
        ))
