from django import forms

from .models import Brand, Cart, CartItem, Category, Customer, Order, OrderItem, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = "__all__"


class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = "__all__"


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = "__all__"


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = "__all__"


class CartForm(forms.ModelForm):
    class Meta:
        model = Cart
        fields = "__all__"


class CartItemForm(forms.ModelForm):
    class Meta:
        model = CartItem
        fields = "__all__"


class SelectCustomerForm(forms.Form):
    customer = forms.ModelChoiceField(
        queryset=Customer.objects.all(),
        label="Выберите клиента",
        empty_label="— выберите —",
    )


class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, initial=1, label="Кол-во")
