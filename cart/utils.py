# cart/utils.py
from .models import Cart, CartItem

def get_cart(request):
    """Возвращает корзину: для авторизованного — по user, для гостя — по сессии."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, user=None)
        return cart


def merge_session_cart_into_user_cart(request):
    """Переносит товары из гостевой (сессионной) корзины в корзину пользователя при входе."""
    if not request.user.is_authenticated:
        return

    session_key = request.session.session_key
    if not session_key:
        return

    # Ищем сессионную корзину
    try:
        session_cart = Cart.objects.get(session_key=session_key, user=None)
    except Cart.DoesNotExist:
        return

    # Получаем или создаем пользовательскую корзину
    user_cart, _ = Cart.objects.get_or_create(user=request.user)

    # Переносим товары
    for item in session_cart.items.all():
        # Если такой товар уже есть в корзине пользователя, увеличиваем количество
        existing_item = user_cart.items.filter(product_name=item.product_name).first()
        if existing_item:
            existing_item.quantity += item.quantity
            existing_item.save()
        else:
            item.cart = user_cart
            item.save()

    # Удаляем пустую сессионную корзину
    session_cart.delete()