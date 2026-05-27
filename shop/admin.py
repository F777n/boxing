from django.contrib import admin

from .models import Brand, Cart, CartItem, Category, Customer, Order, OrderItem, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description_short")
    search_fields = ("name",)

    @admin.display(description="Краткое описание")
    def description_short(self, obj):
        return obj.description[:40] + "..." if len(obj.description) > 40 else obj.description


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "country")
    search_fields = ("name", "country")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "brand", "price_with_currency", "stock")
    list_filter = ("category", "brand")
    search_fields = ("name",)

    @admin.display(description="Цена")
    def price_with_currency(self, obj):
        return f"{obj.price} ₽"


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "phone", "email", "city")
    search_fields = ("full_name", "phone", "email")


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 1


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "updated_at", "items_count", "total_with_currency")
    search_fields = ("customer__full_name",)
    inlines = [CartItemInline]

    @admin.display(description="Кол-во товаров")
    def items_count(self, obj):
        return obj.items.count()

    @admin.display(description="Сумма корзины")
    def total_with_currency(self, obj):
        return f"{obj.total_amount} ₽"


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("id", "cart", "product", "quantity", "line_total")
    list_filter = ("cart",)

    @admin.display(description="Сумма")
    def line_total(self, obj):
        return f"{obj.total_price} ₽"


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "status", "created_at", "items_count", "total_with_currency")
    list_filter = ("status", "created_at")
    search_fields = ("customer__full_name",)
    inlines = [OrderItemInline]

    @admin.display(description="Кол-во позиций")
    def items_count(self, obj):
        return obj.items.count()

    @admin.display(description="Сумма")
    def total_with_currency(self, obj):
        return f"{obj.total_amount} ₽"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "product", "quantity", "line_total")
    list_filter = ("order",)

    @admin.display(description="Сумма позиции")
    def line_total(self, obj):
        return f"{obj.total_price} ₽"
