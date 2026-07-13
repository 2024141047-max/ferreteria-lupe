from django.contrib import admin
from .models import (
    Perfil, Categoria, Producto, Pedido, DetallePedido,
    Proveedor, OrdenCompra, DetalleOrdenCompra, MovimientoInventario,
)


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'rol', 'telefono')
    list_filter = ('rol',)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre',)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio', 'stock', 'activo')
    list_filter = ('categoria', 'activo')
    search_fields = ('nombre',)


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'fecha', 'estado', 'atendido_por')
    list_filter = ('estado',)
    inlines = [DetallePedidoInline]


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'ruc', 'contacto', 'telefono', 'activo')
    list_filter = ('activo',)
    search_fields = ('nombre', 'ruc')


class DetalleOrdenCompraInline(admin.TabularInline):
    model = DetalleOrdenCompra
    extra = 0


@admin.register(OrdenCompra)
class OrdenCompraAdmin(admin.ModelAdmin):
    list_display = ('id', 'proveedor', 'fecha', 'estado', 'creado_por')
    list_filter = ('estado',)
    inlines = [DetalleOrdenCompraInline]


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ('producto', 'tipo', 'cantidad', 'stock_resultante', 'usuario', 'fecha')
    list_filter = ('tipo',)
    search_fields = ('producto__nombre',)
