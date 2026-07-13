import json
from decimal import Decimal
from datetime import datetime, timedelta, date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Sum, F, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import CreateView
from django.urls import reverse_lazy

from django.utils import timezone

from .forms import (
    RegistroForm, ProductoForm, CategoriaForm,
    ProveedorForm, OrdenCompraForm, DetalleOrdenCompraFormSet, MovimientoInventarioForm,
)
from .models import (
    Producto, Categoria, Pedido, DetallePedido, Perfil,
    Proveedor, OrdenCompra, MovimientoInventario,
)


# ---------- Autenticación ----------

class LoginUsuarioView(LoginView):
    template_name = 'core/login.html'


class LogoutUsuarioView(LogoutView):
    pass


class RegistroUsuarioView(CreateView):
    form_class = RegistroForm
    template_name = 'core/registro.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Cuenta creada correctamente. Ya puedes iniciar sesión.')
        return response


def es_vendedor_o_admin(user):
    return user.is_authenticated and hasattr(user, 'perfil') and user.perfil.es_vendedor


def es_admin(user):
    return user.is_authenticated and hasattr(user, 'perfil') and user.perfil.es_admin


# ---------- Catálogo y carrito (carrito guardado en la sesión) ----------

def catalogo(request):
    categorias = Categoria.objects.all()
    categoria_id = request.GET.get('categoria')
    productos = Producto.objects.filter(activo=True)
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    return render(request, 'core/catalogo.html', {
        'productos': productos,
        'categorias': categorias,
        'categoria_id': categoria_id,
    })


def _get_carrito(request):
    return request.session.setdefault('carrito', {})


@login_required
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id, activo=True)
    carrito = _get_carrito(request)
    cantidad = int(request.POST.get('cantidad', 1))
    carrito[str(producto_id)] = carrito.get(str(producto_id), 0) + cantidad
    request.session.modified = True
    messages.success(request, f'"{producto.nombre}" agregado al carrito.')
    return redirect('catalogo')


@login_required
def ver_carrito(request):
    carrito = _get_carrito(request)
    items = []
    total = Decimal('0')
    for producto_id, cantidad in carrito.items():
        producto = Producto.objects.filter(pk=producto_id).first()
        if producto:
            subtotal = producto.precio * cantidad
            total += subtotal
            items.append({'producto': producto, 'cantidad': cantidad, 'subtotal': subtotal})
    return render(request, 'core/carrito.html', {'items': items, 'total': total})


@login_required
def quitar_del_carrito(request, producto_id):
    carrito = _get_carrito(request)
    carrito.pop(str(producto_id), None)
    request.session.modified = True
    return redirect('carrito')


@login_required
def confirmar_pedido(request):
    carrito = _get_carrito(request)
    if not carrito:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('catalogo')

    pedido = Pedido.objects.create(cliente=request.user)
    for producto_id, cantidad in carrito.items():
        producto = Producto.objects.filter(pk=producto_id).first()
        if producto and producto.stock >= cantidad:
            DetallePedido.objects.create(
                pedido=pedido, producto=producto, cantidad=cantidad, precio_unitario=producto.precio
            )
            producto.stock -= cantidad
            producto.save()
    request.session['carrito'] = {}
    request.session.modified = True
    messages.success(request, f'Pedido #{pedido.id} registrado correctamente.')
    return redirect('mis_pedidos')


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user)
    return render(request, 'core/mis_pedidos.html', {'pedidos': pedidos})


# ---------- Panel de gestión (Vendedor / Admin) ----------

@login_required
@user_passes_test(es_vendedor_o_admin)
def panel_pedidos(request):
    pedidos = Pedido.objects.all()
    estado = request.GET.get('estado')
    if estado:
        pedidos = pedidos.filter(estado=estado)
    return render(request, 'core/panel_pedidos.html', {'pedidos': pedidos, 'estados': Pedido.ESTADOS})


@login_required
@user_passes_test(es_vendedor_o_admin)
def actualizar_estado_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id)
    if request.method == 'POST':
        pedido.estado = request.POST.get('estado')
        pedido.atendido_por = request.user
        pedido.save()
        messages.success(request, f'Pedido #{pedido.id} actualizado.')
    return redirect('panel_pedidos')


@login_required
@user_passes_test(es_vendedor_o_admin)
def lista_productos_admin(request):
    productos = Producto.objects.all()
    return render(request, 'core/productos_admin.html', {'productos': productos})


@login_required
@user_passes_test(es_vendedor_o_admin)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado.')
            return redirect('productos_admin')
    else:
        form = ProductoForm()
    return render(request, 'core/producto_form.html', {'form': form, 'accion': 'Crear'})


@login_required
@user_passes_test(es_vendedor_o_admin)
def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado.')
            return redirect('productos_admin')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'core/producto_form.html', {'form': form, 'accion': 'Editar'})


@login_required
@user_passes_test(es_vendedor_o_admin)
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    producto.delete()
    messages.success(request, 'Producto eliminado.')
    return redirect('productos_admin')


@login_required
@user_passes_test(es_vendedor_o_admin)
def gestion_categorias(request):
    categorias = Categoria.objects.all()
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada.')
            return redirect('categorias')
    else:
        form = CategoriaForm()
    return render(request, 'core/categorias.html', {'categorias': categorias, 'form': form})


# ---------- Reportes (solo Admin) ----------

@login_required
@user_passes_test(es_admin)
def reportes(request):
    hoy = datetime.now().date()
    hace_30_dias = hoy - timedelta(days=30)

    ventas_por_dia = (
        DetallePedido.objects.filter(pedido__fecha__date__gte=hace_30_dias)
        .annotate(fecha=F('pedido__fecha__date'))
        .values('fecha')
        .annotate(total=Sum(F('cantidad') * F('precio_unitario')))
        .order_by('fecha')
    )

    top_productos = (
        DetallePedido.objects.values('producto__nombre')
        .annotate(cantidad_vendida=Sum('cantidad'), ingresos=Sum(F('cantidad') * F('precio_unitario')))
        .order_by('-cantidad_vendida')[:5]
    )

    pedidos_por_estado = Pedido.objects.values('estado').annotate(total=Count('id'))

    total_general = DetallePedido.objects.aggregate(t=Sum(F('cantidad') * F('precio_unitario')))['t'] or 0

    def convertir(valor):
        if isinstance(valor, Decimal):
            return float(valor)
        if isinstance(valor, date):
            return valor.strftime('%d/%m')
        return valor

    def serializar(lista):
        return json.dumps([{k: convertir(v) for k, v in fila.items()} for fila in lista])

    return render(request, 'core/reportes.html', {
        'ventas_por_dia': serializar(ventas_por_dia),
        'top_productos': serializar(top_productos),
        'pedidos_por_estado': serializar(pedidos_por_estado),
        'total_general': total_general,
    })


# ---------- Inventario (solo Admin) ----------
# Proveedores, ordenes de compra y movimientos de stock son de uso
# exclusivo del rol Administrador.

def _registrar_movimiento(producto, tipo, cantidad, motivo, usuario, orden_compra=None):
    """Aplica el efecto de un movimiento sobre el stock del producto y deja el registro."""
    if tipo == MovimientoInventario.TIPO_SALIDA:
        producto.stock -= cantidad
    else:
        producto.stock += cantidad
    producto.save()
    return MovimientoInventario.objects.create(
        producto=producto,
        tipo=tipo,
        cantidad=cantidad,
        motivo=motivo,
        stock_resultante=producto.stock,
        usuario=usuario,
        orden_compra=orden_compra,
    )


@login_required
@user_passes_test(es_admin)
def lista_proveedores(request):
    proveedores = Proveedor.objects.all()
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor registrado.')
            return redirect('proveedores')
    else:
        form = ProveedorForm()
    return render(request, 'core/proveedores.html', {'proveedores': proveedores, 'form': form})


@login_required
@user_passes_test(es_admin)
def editar_proveedor(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, pk=proveedor_id)
    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Proveedor actualizado.')
            return redirect('proveedores')
    else:
        form = ProveedorForm(instance=proveedor)
    return render(request, 'core/proveedor_form.html', {'form': form, 'proveedor': proveedor})


@login_required
@user_passes_test(es_admin)
def eliminar_proveedor(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, pk=proveedor_id)
    if proveedor.ordenes_compra.exists():
        proveedor.activo = False
        proveedor.save()
        messages.warning(request, 'El proveedor tiene ordenes de compra asociadas, se marco como inactivo en vez de eliminarlo.')
    else:
        proveedor.delete()
        messages.success(request, 'Proveedor eliminado.')
    return redirect('proveedores')


@login_required
@user_passes_test(es_admin)
def lista_ordenes_compra(request):
    ordenes = OrdenCompra.objects.select_related('proveedor').all()
    estado = request.GET.get('estado')
    if estado:
        ordenes = ordenes.filter(estado=estado)
    return render(request, 'core/ordenes_compra.html', {'ordenes': ordenes, 'estados': OrdenCompra.ESTADOS})


@login_required
@user_passes_test(es_admin)
def crear_orden_compra(request):
    if request.method == 'POST':
        form = OrdenCompraForm(request.POST)
        formset = DetalleOrdenCompraFormSet(request.POST, instance=OrdenCompra())
        if form.is_valid() and formset.is_valid():
            orden = form.save(commit=False)
            orden.creado_por = request.user
            orden.save()
            formset.instance = orden
            formset.save()
            messages.success(request, f'Orden de compra #{orden.id} creada.')
            return redirect('detalle_orden_compra', orden_id=orden.id)
    else:
        form = OrdenCompraForm()
        formset = DetalleOrdenCompraFormSet(instance=OrdenCompra())
    return render(request, 'core/orden_compra_form.html', {'form': form, 'formset': formset})


@login_required
@user_passes_test(es_admin)
def detalle_orden_compra(request, orden_id):
    orden = get_object_or_404(OrdenCompra, pk=orden_id)
    return render(request, 'core/orden_compra_detalle.html', {'orden': orden})


@login_required
@user_passes_test(es_admin)
def recibir_orden_compra(request, orden_id):
    orden = get_object_or_404(OrdenCompra, pk=orden_id)
    if request.method == 'POST' and orden.estado == OrdenCompra.ESTADO_PENDIENTE:
        for detalle in orden.detalles.select_related('producto'):
            _registrar_movimiento(
                producto=detalle.producto,
                tipo=MovimientoInventario.TIPO_ENTRADA,
                cantidad=detalle.cantidad,
                motivo=f'Recepcion de orden de compra #{orden.id}',
                usuario=request.user,
                orden_compra=orden,
            )
        orden.estado = OrdenCompra.ESTADO_RECIBIDA
        orden.fecha_recepcion = timezone.now()
        orden.save()
        messages.success(request, f'Orden de compra #{orden.id} recibida. Stock actualizado.')
    return redirect('detalle_orden_compra', orden_id=orden.id)


@login_required
@user_passes_test(es_admin)
def cancelar_orden_compra(request, orden_id):
    orden = get_object_or_404(OrdenCompra, pk=orden_id)
    if request.method == 'POST' and orden.estado == OrdenCompra.ESTADO_PENDIENTE:
        orden.estado = OrdenCompra.ESTADO_CANCELADA
        orden.save()
        messages.success(request, f'Orden de compra #{orden.id} cancelada.')
    return redirect('detalle_orden_compra', orden_id=orden.id)


@login_required
@user_passes_test(es_admin)
def lista_movimientos(request):
    movimientos = MovimientoInventario.objects.select_related('producto', 'usuario').all()
    producto_id = request.GET.get('producto')
    if producto_id:
        movimientos = movimientos.filter(producto_id=producto_id)
    return render(request, 'core/movimientos.html', {
        'movimientos': movimientos,
        'productos': Producto.objects.all(),
        'producto_id': producto_id,
    })


@login_required
@user_passes_test(es_admin)
def registrar_movimiento(request):
    if request.method == 'POST':
        form = MovimientoInventarioForm(request.POST)
        if form.is_valid():
            _registrar_movimiento(
                producto=form.cleaned_data['producto'],
                tipo=form.cleaned_data['tipo'],
                cantidad=form.cleaned_data['cantidad'],
                motivo=form.cleaned_data['motivo'],
                usuario=request.user,
            )
            messages.success(request, 'Movimiento de inventario registrado.')
            return redirect('movimientos')
    else:
        form = MovimientoInventarioForm()
    return render(request, 'core/movimiento_form.html', {'form': form})
