# cart/views.py
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import CartItem, Order
from .utils import get_cart


def cart_detail_view(request):
    cart = get_cart(request)
    # Считаем общую сумму прямо здесь на бэкенде
    total_price = sum(item.total_price() for item in cart.items.all())
    
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'total_price': total_price,  # передаем сумму
    })

def add_to_cart_view(request):
    """Добавление товара в корзину (упрощённо: через POST с названием и ценой)."""
    if request.method == 'POST':
        product_name = request.POST.get('product_name')
        price = request.POST.get('price')
        quantity = int(request.POST.get('quantity', 1))
        
        if not product_name or not price:
            messages.error(request, 'Название и цена обязательны.')
            return redirect('cart:detail')
        
        cart = get_cart(request)
        # Если товар уже есть — увеличиваем количество
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_name=product_name,
            defaults={'price': price, 'quantity': quantity}
        )
        if not created:
            item.quantity += quantity
            item.save()
        
        messages.success(request, f'Товар "{product_name}" добавлен в корзину.')
    return redirect('cart:detail')


def remove_from_cart_view(request, item_id):
    """Удаление товара из корзины."""
    cart = get_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    item.delete()
    messages.success(request, 'Товар удалён из корзины.')
    return redirect('cart:detail')



@login_required
def checkout_view(request):
    cart = get_cart(request)
    if not cart.items.exists():
        messages.error(request, 'Ваша корзина пуста.')
        return redirect('cart:detail')

    # Суммируем и принудительно делаем Decimal
    total = sum((item.total_price() for item in cart.items.all()), Decimal('0.00'))
    
    order = Order.objects.create(user=request.user, total_price=total)
    cart.items.all().delete()
    
    messages.success(request, f'Заказ №{order.id} успешно оформлен!')
    return redirect('accounts:profile')