from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import SeatCategory

from .cart import Cart
from .forms import CartAddForm


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(
        SeatCategory.objects.select_related("event"),
        pk=product_id,
    )

    if not product.event.available:
        messages.error(
            request, "Продажа билетов на мероприятие закрыта."
        )
        return redirect("catalog:product_list")

    form = CartAddForm(request.POST)

    if not form.is_valid():
        messages.error(request, "Некорректное количество.")
        return redirect(product.get_absolute_url())

    cart = Cart(request)

    quantity = form.cleaned_data["quantity"]
    replace = form.cleaned_data["replace"]

    requested = (
        quantity
        if replace
        else cart.get_quantity(product) + quantity
    )

    result = cart.add(
        product, quantity, replace=replace
    )

    if result < requested:
        messages.warning(
            request,
            f"Доступно только {product.stock} мест."
        )
    else:
        messages.success(
            request, f"Билетов в корзине: {result}."
        )

    return redirect("cart:detail")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    cart.items.pop(str(product_id), None)
    cart.save()

    messages.info(request, "Билеты удалены из корзины.")
    return redirect("cart:detail")


def cart_detail(request):
    cart = Cart(request)
    lines = cart.lines()

    available_ids = {
        str(line.product.pk) for line in lines
    }
    missing_ids = set(cart.items) - available_ids

    if missing_ids:
        for key in missing_ids:
            cart.items.pop(key, None)

        cart.save()
        messages.warning(
            request,
            "Недоступные позиции удалены из корзины."
        )

    return render(
        request,
        "cart/detail.html",
        {
            "lines": lines,
            "total": cart.total_price(),
        },
    )
