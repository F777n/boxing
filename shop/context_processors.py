from .models import Cart


def cart_badge(request):
    customer_id = request.session.get("customer_id")
    count = 0
    if customer_id:
        cart = Cart.objects.filter(customer_id=customer_id).first()
        if cart:
            count = cart.items.count()
    return {"cart_count": count}
