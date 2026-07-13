from django.urls import path
from . import views

urlpatterns = [
    # Autenticación
    path('login/', views.LoginUsuarioView.as_view(), name='login'),
    path('logout/', views.LogoutUsuarioView.as_view(), name='logout'),
    path('registro/', views.RegistroUsuarioView.as_view(), name='registro'),

    # Catálogo y carrito
    path('', views.catalogo, name='catalogo'),
    path('carrito/', views.ver_carrito, name='carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/quitar/<int:producto_id>/', views.quitar_del_carrito, name='quitar_del_carrito'),
    path('carrito/confirmar/', views.confirmar_pedido, name='confirmar_pedido'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),

    # Panel de gestión
    path('panel/pedidos/', views.panel_pedidos, name='panel_pedidos'),
    path('panel/pedidos/<int:pedido_id>/estado/', views.actualizar_estado_pedido, name='actualizar_estado_pedido'),
    path('panel/productos/', views.lista_productos_admin, name='productos_admin'),
    path('panel/productos/crear/', views.crear_producto, name='crear_producto'),
    path('panel/productos/<int:producto_id>/editar/', views.editar_producto, name='editar_producto'),
    path('panel/productos/<int:producto_id>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    path('panel/categorias/', views.gestion_categorias, name='categorias'),

    # Reportes
    path('panel/reportes/', views.reportes, name='reportes'),

    # Inventario (solo Administrador): proveedores, órdenes de compra, movimientos
    path('panel/proveedores/', views.lista_proveedores, name='proveedores'),
    path('panel/proveedores/<int:proveedor_id>/editar/', views.editar_proveedor, name='editar_proveedor'),
    path('panel/proveedores/<int:proveedor_id>/eliminar/', views.eliminar_proveedor, name='eliminar_proveedor'),

    path('panel/ordenes-compra/', views.lista_ordenes_compra, name='ordenes_compra'),
    path('panel/ordenes-compra/crear/', views.crear_orden_compra, name='crear_orden_compra'),
    path('panel/ordenes-compra/<int:orden_id>/', views.detalle_orden_compra, name='detalle_orden_compra'),
    path('panel/ordenes-compra/<int:orden_id>/recibir/', views.recibir_orden_compra, name='recibir_orden_compra'),
    path('panel/ordenes-compra/<int:orden_id>/cancelar/', views.cancelar_orden_compra, name='cancelar_orden_compra'),

    path('panel/inventario/movimientos/', views.lista_movimientos, name='movimientos'),
    path('panel/inventario/movimientos/registrar/', views.registrar_movimiento, name='registrar_movimiento'),
]
