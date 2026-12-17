from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from cart.cart import Cart, PROMO_SESSION_KEY

from .services import PromoError, validate_promo


@require_POST
def apply_promo(request):
    cart = Cart(request)

    code = request.POST.get("code", "").strip().upper()

    if not cart.lines():
        messages.error(request, "Корзина пуста.")
        return redirect("cart:detail")

    if not code or len(code) > 50:
        messages.error(
            request, "Введите корректный промокод."
        )
        return redirect("cart:detail")

    try:
        promo = validate_promo(
            code, cart.total_price()
        )
    except PromoError as error:
        messages.error(request, str(error))
        return redirect("cart:detail")

    request.session[PROMO_SESSION_KEY] = promo.code

    messages.success(
        request, f"Промокод {promo.code} применён."
    )
    return redirect("cart:detail")


@require_POST
def remove_promo(request):
    request.session.pop(PROMO_SESSION_KEY, None)

    messages.info(request, "Промокод удалён.")
    return redirect("cart:detail")
