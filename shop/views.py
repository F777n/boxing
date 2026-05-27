from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from django.shortcuts import render

from .forms import BrandForm, CategoryForm, CustomerForm, OrderForm, OrderItemForm, ProductForm
from .models import Brand, Category, Customer, Order, OrderItem, Product


def home(request):
    return render(request, "shop/home.html")


def catalog(request):
    products = Product.objects.select_related("category", "brand").all()
    return render(request, "shop/catalog.html", {"products": products})


def crud_dashboard(request):
    entities = [
        {"title": "Категории", "url_name": "shop:category_list"},
        {"title": "Бренды", "url_name": "shop:brand_list"},
        {"title": "Товары", "url_name": "shop:product_list"},
        {"title": "Клиенты", "url_name": "shop:customer_list"},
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
