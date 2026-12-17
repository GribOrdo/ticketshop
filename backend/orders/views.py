from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import OperationalError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.cart import Cart, PROMO_SESSION_KEY, cart_summary
from promotions.services import PromoError

from .forms import OrderForm
from .services import OrderError, place_order, cancel_order


@login_required
def checkout(request):
    cart = Cart(request)

    if not cart.items:
        messages.info(request, "Корзина пуста.")
        return redirect("cart:detail")

    if request.method == "POST":
        form = OrderForm(request.POST)

        if form.is_valid():
            try:
                order = place_order(
                    request.user,
                    form.cleaned_data,
                    cart.items,
                    request.session.get(
                        PROMO_SESSION_KEY, ""
                    ),
                )
            except (OrderError, PromoError) as error:
                messages.error(request, str(error))
                return redirect("cart:detail")

            except OperationalError as error:
                if "locked" not in str(error).lower():
                    raise

                messages.error(
                    request,
                    "База данных занята. Повторите попытку."
                )
                return redirect("cart:detail")

            cart.clear()

            messages.success(
                request,
                f"Заказ №{order.pk} успешно оформлен."
            )

            return redirect(order)
    else:
        form = OrderForm(
            initial={
                "full_name":
                    request.user.get_full_name()
            }
        )

    context = cart_summary(cart)
    context["form"] = form

    return render(
        request,
        "orders/checkout.html",
        context,
    )


@login_required
def order_list(request):
    orders = request.user.orders.prefetch_related("items")

    return render(
        request,
        "orders/order_list.html",
        {"orders": orders},
    )


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        request.user.orders.prefetch_related(
            "items__product__event"
        ),
        pk=pk,
    )

    return render(
        request,
        "orders/order_detail.html",
        {"order": order},
    )


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(
        request.user.orders, pk=pk
    )

    try:
        cancel_order(order)

        messages.success(
            request,
            "Заказ отменён. Места возвращены в продажу."
        )
    except OrderError as error:
        messages.error(request, str(error))

    return redirect(order)