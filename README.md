# Ferretería Lupe - Sistema de Ventas (Django)

Sistema web de ventas para la Ferretería Lupe, con catálogo, carrito de compras,
gestión de pedidos, roles de usuario y reportes con gráficos.

## Roles del sistema
- **Cliente**: navega el catálogo, arma su carrito y confirma pedidos.
- **Vendedor**: gestiona productos, categorías y actualiza el estado de los pedidos.
- **Administrador**: todo lo anterior + acceso a Reportes (ventas por día, top productos, pedidos por estado) + módulo de Inventario (proveedores, órdenes de compra y movimientos de stock).

## Instalación

```bash
python3 -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install django
python3 manage.py migrate
python3 manage.py cargar_datos_demo   # crea usuarios y productos de ferretería de prueba
python3 manage.py runserver
```

Abre http://127.0.0.1:8000/

Datos demo incluidos: 4 categorías (Herramientas manuales, Electricidad, Pinturas y acabados, Materiales de construcción) y 15 productos típicos de ferretería.

## Usuarios de prueba (creados por cargar_datos_demo)
| Usuario     | Contraseña    | Rol            |
|-------------|---------------|----------------|
| admin       | admin1234     | Administrador  |
| vendedor1   | vendedor1234  | Vendedor       |
| cliente1    | cliente1234   | Cliente        |

También puedes entrar a `/admin/` con el usuario `admin` (panel administrativo de Django).

## Estructura del proyecto
```
tiendaweb/
├── tiendaweb/          # Configuración del proyecto (settings, urls)
├── core/               # App principal
│   ├── models.py       # Perfil, Categoria, Producto, Pedido, DetallePedido, Proveedor, OrdenCompra, DetalleOrdenCompra, MovimientoInventario
│   ├── views.py        # Lógica de catálogo, carrito, pedidos, panel, reportes e inventario
│   ├── forms.py        # Formularios de registro, producto y categoría
│   ├── signals.py      # Crea automáticamente un Perfil al registrar un usuario
│   ├── admin.py        # Registro de modelos en el admin de Django
│   ├── urls.py
│   └── templates/core/ # Plantillas HTML (Bootstrap 5 + Chart.js)
└── manage.py
```

## Funcionalidades implementadas
1. Registro e inicio de sesión de usuarios.
2. Catálogo de productos filtrable por categoría.
3. Carrito de compras (basado en sesión).
4. Confirmación de pedido (descuenta stock automáticamente).
5. Historial de pedidos por cliente.
6. Panel de gestión de pedidos (cambiar estado: pendiente → en proceso → completado/cancelado).
7. CRUD de productos y categorías (Vendedor/Admin).
8. Reportes con gráficos (Chart.js): ventas por día, top 5 productos, pedidos por estado.
9. Control de acceso por rol usando decoradores (`login_required`, `user_passes_test`).
10. Módulo de Inventario (solo Administrador):
    - CRUD de proveedores.
    - Órdenes de compra con detalle de productos, cantidades y precios.
    - Recepción de orden de compra: actualiza el stock automáticamente y genera un movimiento de tipo Entrada por cada producto.
    - Registro manual de movimientos de inventario (Entrada, Salida, Ajuste), con validación de stock disponible.
    - Historial de movimientos filtrable por producto, con trazabilidad de usuario y stock resultante.

## Notas para la sustentación
- El modelo `Perfil` extiende el `User` de Django (OneToOne) para no modificar el modelo base.
- Un `signal` (`post_save`) crea el `Perfil` automáticamente cuando se registra un usuario nuevo (rol Cliente por defecto).
- El total de un pedido se calcula dinámicamente sumando `cantidad * precio_unitario` de sus detalles (no se guarda como campo fijo, evitando inconsistencias).
- Las imágenes de productos se guardan en `/media/productos/`.
- El módulo de Inventario está restringido exclusivamente al rol Administrador (proveedores, órdenes de compra y movimientos), ya que implica cambios directos sobre el stock y datos sensibles de la cadena de abastecimiento.
- Los movimientos de inventario (`MovimientoInventario`) guardan el `stock_resultante` en cada registro, lo que permite auditar el histórico de stock de un producto en cualquier momento sin recalcularlo.
- Al recibir una orden de compra, el sistema genera automáticamente un `MovimientoInventario` de tipo Entrada por cada línea de detalle, enlazado a la orden (`orden_compra`), evitando doble registro manual.
