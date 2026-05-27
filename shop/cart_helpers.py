from django.shortcuts import get_object_or_404

from .models import Cart, CartItem, Customer, Product


def get_session_customer(request):
    customer_id = request.session.get("customer_id")
    if not customer_id:
        return None
    return Customer.objects.filter(pk=customer_id).first()


def get_or_create_cart(customer):
    cart, _ = Cart.objects.get_or_create(customer=customer)
    return cart


def add_product_to_cart(cart, product, quantity):
    quantity = max(1, int(quantity))
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={"quantity": quantity},
    )
    if not created:
        item.quantity += quantity
        if item.quantity > product.stock:
            item.quantity = product.stock
        item.save()
    return item


def get_cart_items(cart):
    return cart.items.select_related("product", "product__brand", "product__category")
