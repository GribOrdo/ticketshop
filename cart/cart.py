from dataclasses import dataclass
from decimal import Decimal

from catalog.models import SeatCategory

CART_SESSION_KEY = "cart"
PROMO_SESSION_KEY = "promo_code"


@dataclass
class CartLine:
    product: SeatCategory
    quantity: int

    @property
    def total(self):
        return self.product.price * self.quantity


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(CART_SESSION_KEY, {})

    def get_quantity(self, product):
        return self.items.get(str(product.pk), 0)

    def add(self, product, quantity=1, replace=False):
        key = str(product.pk)

        if not replace:
            quantity += self.get_quantity(product)

        quantity = min(quantity, product.stock)

        if quantity > 0:
            self.items[key] = quantity
        else:
            self.items.pop(key, None)

        self.save()
        return quantity

    def remove(self, product):
        self.items.pop(str(product.pk), None)
        self.save()

    def clear(self):
        self.items = {}
        self.session.pop(PROMO_SESSION_KEY, None)
        self.save()

    def save(self):
        self.session[CART_SESSION_KEY] = self.items
        self.session.modified = True

    def lines(self):
        products = SeatCategory.objects.filter(
            pk__in=self.items.keys()
        ).select_related("event")

        return [
            CartLine(
                product,
                self.items[str(product.pk)]
            )
            for product in products
        ]

    def total_price(self):
        return sum(
            (line.total for line in self.lines()),
            Decimal("0.00"),
        )

    def __len__(self):
        return sum(self.items.values())

def cart_summary(cart):
    from promotions.services import preview_discount

    lines = cart.lines()

    subtotal = sum(
        (line.total for line in lines),
        Decimal("0.00"),
    )

    code = cart.session.get(PROMO_SESSION_KEY, "")

    discount, promo_error = preview_discount(
        code, subtotal
    )

    return {
        "lines": lines,
        "subtotal": subtotal,
        "discount": discount,
        "total": subtotal - discount,
        "promo_code": code,
        "promo_error": promo_error,
    }