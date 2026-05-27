from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .cart_helpers import (
    add_product_to_cart,
    get_cart_items,
    get_or_create_cart,
    get_session_customer,
)
from .forms import (
    AddToCartForm,
    BrandForm,
    CartForm,
    CartItemForm,
    CategoryForm,
    CustomerForm,
    OrderForm,
    OrderItemForm,
    ProductForm,
    SelectCustomerForm,
)
from .models import Brand, Cart, CartItem, Category, Customer, Order, OrderItem, Product


def home(request):
    return render(request, "shop/home.html")


def catalog(request):
    products = Product.objects.select_related("category", "brand").all()
    customer = get_session_customer(request)
    return render(
        request,
        "shop/catalog.html",
        {
            "products": products,
            "customer": customer,
            "add_form": AddToCartForm(),
        },
    )


def cart_view(request):
    customer = get_session_customer(request)
    select_form = SelectCustomerForm()
    cart = None
    items = []
    total = 0

    if customer:
        cart = get_or_create_cart(customer)
        items = list(get_cart_items(cart))
        total = cart.total_amount

    return render(
        request,
        "shop/cart.html",
        {
            "customer": customer,
            "cart": cart,
            "items": items,
            "total": total,
            "select_form": select_form,
        },
    )


@require_POST
def cart_select_customer(request):
    form = SelectCustomerForm(request.POST)
    if form.is_valid():
        customer = form.cleaned_data["customer"]
        request.session["customer_id"] = customer.pk
        get_or_create_cart(customer)
        messages.success(request, f"Корзина привязана к клиенту: {customer.full_name}")
    else:
        messages.error(request, "Выберите клиента из списка")
    return redirect("shop:cart")


@require_POST
def add_to_cart(request, product_id):
    customer = get_session_customer(request)
    if not customer:
        messages.warning(request, "Сначала выберите клиента на странице корзины")
        return redirect("shop:cart")

    product = get_object_or_404(Product, pk=product_id)
    form = AddToCartForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Укажите корректное количество")
        return redirect("shop:catalog")

    quantity = form.cleaned_data["quantity"]
    if quantity > product.stock:
        messages.error(request, f"На складе только {product.stock} шт.")
        return redirect("shop:catalog")

    cart = get_or_create_cart(customer)
    add_product_to_cart(cart, product, quantity)
    messages.success(request, f"«{product.name}» добавлен в корзину")
    return redirect("shop:catalog")


@require_POST
def cart_update_item(request, item_id):
    customer = get_session_customer(request)
    if not customer:
        return redirect("shop:cart")

    item = get_object_or_404(CartItem, pk=item_id, cart__customer=customer)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity < 1:
        item.delete()
        messages.info(request, "Позиция удалена из корзины")
    else:
        if quantity > item.product.stock:
            quantity = item.product.stock
            messages.warning(request, f"Максимум на складе: {quantity} шт.")
        item.quantity = quantity
        item.save()
        messages.success(request, "Количество обновлено")
    return redirect("shop:cart")


@require_POST
def cart_remove_item(request, item_id):
    customer = get_session_customer(request)
    if not customer:
        return redirect("shop:cart")

    item = get_object_or_404(CartItem, pk=item_id, cart__customer=customer)
    name = item.product.name
    item.delete()
    messages.info(request, f"«{name}» удалён из корзины")
    return redirect("shop:cart")


@require_POST
def cart_checkout(request):
    customer = get_session_customer(request)
    if not customer:
        messages.warning(request, "Сначала выберите клиента")
        return redirect("shop:cart")

    cart = get_or_create_cart(customer)
    items = list(get_cart_items(cart))
    if not items:
        messages.warning(request, "Корзина пуста")
        return redirect("shop:cart")

    with transaction.atomic():
        order = Order.objects.create(customer=customer, status="new")
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
            )
            item.product.stock -= item.quantity
            if item.product.stock < 0:
                item.product.stock = 0
            item.product.save(update_fields=["stock"])
        cart.items.all().delete()

    messages.success(request, f"Заказ №{order.pk} оформлен! Спасибо за покупку.")
    return redirect("shop:cart")


def crud_dashboard(request):
    entities = [
        {"title": "Категории", "url_name": "shop:category_list"},
        {"title": "Бренды", "url_name": "shop:brand_list"},
        {"title": "Товары", "url_name": "shop:product_list"},
        {"title": "Клиенты", "url_name": "shop:customer_list"},
        {"title": "Корзины", "url_name": "shop:cart_list"},
        {"title": "Позиции корзины", "url_name": "shop:cartitem_list"},
        {"title": "Заказы", "url_name": "shop:order_list"},
        {"title": "Позиции заказа", "url_name": "shop:orderitem_list"},
    ]
    return render(request, "shop/crud_dashboard.html", {"entities": entities})


class BaseEntityListView(ListView):
    template_name = "shop/entity_list.html"
    context_object_name = "objects"
    page_title = ""
    create_url_name = ""
    edit_url_name = ""
    delete_url_name = ""
    list_headers = []
    list_fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rows = []
        for obj in context["objects"]:
            values = [self._resolve_attr(obj, field) for field in self.list_fields]
            rows.append(
                {
                    "id": obj.pk,
                    "values": values,
                    "edit_url": reverse_lazy(self.edit_url_name, kwargs={"pk": obj.pk}),
                    "delete_url": reverse_lazy(self.delete_url_name, kwargs={"pk": obj.pk}),
                }
            )
        context.update(
            {
                "page_title": self.page_title,
                "headers": self.list_headers,
                "rows": rows,
                "create_url": reverse_lazy(self.create_url_name),
            }
        )
        return context

    def _resolve_attr(self, obj, field):
        value = obj
        for attr in field.split("."):
            value = getattr(value, attr)
        return value() if callable(value) else value


class BaseEntityCreateView(CreateView):
    template_name = "shop/entity_form.html"
    success_url = reverse_lazy("shop:crud_dashboard")
    page_title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        context["is_edit"] = False
        return context


class BaseEntityUpdateView(UpdateView):
    template_name = "shop/entity_form.html"
    success_url = reverse_lazy("shop:crud_dashboard")
    page_title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        context["is_edit"] = True
        return context


class BaseEntityDeleteView(DeleteView):
    template_name = "shop/entity_confirm_delete.html"
    success_url = reverse_lazy("shop:crud_dashboard")
    page_title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        return context


class CategoryListView(BaseEntityListView):
    model = Category
    page_title = "Категории"
    create_url_name = "shop:category_create"
    edit_url_name = "shop:category_update"
    delete_url_name = "shop:category_delete"
    list_headers = ["ID", "Название", "Описание"]
    list_fields = ["id", "name", "description"]


class CategoryCreateView(BaseEntityCreateView):
    model = Category
    form_class = CategoryForm
    page_title = "Создать категорию"


class CategoryUpdateView(BaseEntityUpdateView):
    model = Category
    form_class = CategoryForm
    page_title = "Редактировать категорию"


class CategoryDeleteView(BaseEntityDeleteView):
    model = Category
    page_title = "Удалить категорию"


class BrandListView(BaseEntityListView):
    model = Brand
    page_title = "Бренды"
    create_url_name = "shop:brand_create"
    edit_url_name = "shop:brand_update"
    delete_url_name = "shop:brand_delete"
    list_headers = ["ID", "Название", "Страна"]
    list_fields = ["id", "name", "country"]


class BrandCreateView(BaseEntityCreateView):
    model = Brand
    form_class = BrandForm
    page_title = "Создать бренд"


class BrandUpdateView(BaseEntityUpdateView):
    model = Brand
    form_class = BrandForm
    page_title = "Редактировать бренд"


class BrandDeleteView(BaseEntityDeleteView):
    model = Brand
    page_title = "Удалить бренд"


class ProductListView(BaseEntityListView):
    model = Product
    page_title = "Товары"
    create_url_name = "shop:product_create"
    edit_url_name = "shop:product_update"
    delete_url_name = "shop:product_delete"
    list_headers = ["ID", "Название", "Категория", "Бренд", "Цена", "Остаток"]
    list_fields = ["id", "name", "category.name", "brand.name", "price", "stock"]


class ProductCreateView(BaseEntityCreateView):
    model = Product
    form_class = ProductForm
    page_title = "Создать товар"


class ProductUpdateView(BaseEntityUpdateView):
    model = Product
    form_class = ProductForm
    page_title = "Редактировать товар"


class ProductDeleteView(BaseEntityDeleteView):
    model = Product
    page_title = "Удалить товар"


class CustomerListView(BaseEntityListView):
    model = Customer
    page_title = "Клиенты"
    create_url_name = "shop:customer_create"
    edit_url_name = "shop:customer_update"
    delete_url_name = "shop:customer_delete"
    list_headers = ["ID", "ФИО", "Телефон", "Email", "Город"]
    list_fields = ["id", "full_name", "phone", "email", "city"]


class CustomerCreateView(BaseEntityCreateView):
    model = Customer
    form_class = CustomerForm
    page_title = "Создать клиента"


class CustomerUpdateView(BaseEntityUpdateView):
    model = Customer
    form_class = CustomerForm
    page_title = "Редактировать клиента"


class CustomerDeleteView(BaseEntityDeleteView):
    model = Customer
    page_title = "Удалить клиента"


class CartListView(BaseEntityListView):
    model = Cart
    page_title = "Корзины"
    create_url_name = "shop:cart_create"
    edit_url_name = "shop:cart_update"
    delete_url_name = "shop:cart_delete"
    list_headers = ["ID", "Клиент", "Обновлено", "Сумма"]
    list_fields = ["id", "customer.full_name", "updated_at", "total_amount"]


class CartCreateView(BaseEntityCreateView):
    model = Cart
    form_class = CartForm
    page_title = "Создать корзину"


class CartUpdateView(BaseEntityUpdateView):
    model = Cart
    form_class = CartForm
    page_title = "Редактировать корзину"


class CartDeleteView(BaseEntityDeleteView):
    model = Cart
    page_title = "Удалить корзину"


class CartItemListView(BaseEntityListView):
    model = CartItem
    page_title = "Позиции корзины"
    create_url_name = "shop:cartitem_create"
    edit_url_name = "shop:cartitem_update"
    delete_url_name = "shop:cartitem_delete"
    list_headers = ["ID", "Корзина", "Товар", "Количество", "Сумма"]
    list_fields = ["id", "cart.id", "product.name", "quantity", "total_price"]


class CartItemCreateView(BaseEntityCreateView):
    model = CartItem
    form_class = CartItemForm
    page_title = "Добавить товар в корзину"


class CartItemUpdateView(BaseEntityUpdateView):
    model = CartItem
    form_class = CartItemForm
    page_title = "Изменить позицию корзины"


class CartItemDeleteView(BaseEntityDeleteView):
    model = CartItem
    page_title = "Удалить позицию корзины"


class OrderListView(BaseEntityListView):
    model = Order
    page_title = "Заказы"
    create_url_name = "shop:order_create"
    edit_url_name = "shop:order_update"
    delete_url_name = "shop:order_delete"
    list_headers = ["ID", "Клиент", "Дата", "Статус"]
    list_fields = ["id", "customer.full_name", "created_at", "status"]


class OrderCreateView(BaseEntityCreateView):
    model = Order
    form_class = OrderForm
    page_title = "Создать заказ"


class OrderUpdateView(BaseEntityUpdateView):
    model = Order
    form_class = OrderForm
    page_title = "Редактировать заказ"


class OrderDeleteView(BaseEntityDeleteView):
    model = Order
    page_title = "Удалить заказ"


class OrderItemListView(BaseEntityListView):
    model = OrderItem
    page_title = "Позиции заказа"
    create_url_name = "shop:orderitem_create"
    edit_url_name = "shop:orderitem_update"
    delete_url_name = "shop:orderitem_delete"
    list_headers = ["ID", "Заказ", "Товар", "Количество", "Сумма"]
    list_fields = ["id", "order.id", "product.name", "quantity", "total_price"]


class OrderItemCreateView(BaseEntityCreateView):
    model = OrderItem
    form_class = OrderItemForm
    page_title = "Создать позицию заказа"


class OrderItemUpdateView(BaseEntityUpdateView):
    model = OrderItem
    form_class = OrderItemForm
    page_title = "Редактировать позицию заказа"


class OrderItemDeleteView(BaseEntityDeleteView):
    model = OrderItem
    page_title = "Удалить позицию заказа"
