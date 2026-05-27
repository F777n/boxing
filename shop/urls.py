from django.urls import path

from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/select-customer/', views.cart_select_customer, name='cart_select_customer'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/item/<int:item_id>/update/', views.cart_update_item, name='cart_update_item'),
    path('cart/item/<int:item_id>/remove/', views.cart_remove_item, name='cart_remove_item'),
    path('cart/checkout/', views.cart_checkout, name='cart_checkout'),
    path('crud/', views.crud_dashboard, name='crud_dashboard'),

    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/edit/', views.CategoryUpdateView.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),

    path('brands/', views.BrandListView.as_view(), name='brand_list'),
    path('brands/create/', views.BrandCreateView.as_view(), name='brand_create'),
    path('brands/<int:pk>/edit/', views.BrandUpdateView.as_view(), name='brand_update'),
    path('brands/<int:pk>/delete/', views.BrandDeleteView.as_view(), name='brand_delete'),

    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('products/<int:pk>/edit/', views.ProductUpdateView.as_view(), name='product_update'),
    path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),

    path('customers/', views.CustomerListView.as_view(), name='customer_list'),
    path('customers/create/', views.CustomerCreateView.as_view(), name='customer_create'),
    path('customers/<int:pk>/edit/', views.CustomerUpdateView.as_view(), name='customer_update'),
    path('customers/<int:pk>/delete/', views.CustomerDeleteView.as_view(), name='customer_delete'),

    path('carts/', views.CartListView.as_view(), name='cart_list'),
    path('carts/create/', views.CartCreateView.as_view(), name='cart_create'),
    path('carts/<int:pk>/edit/', views.CartUpdateView.as_view(), name='cart_update'),
    path('carts/<int:pk>/delete/', views.CartDeleteView.as_view(), name='cart_delete'),

    path('cart-items/', views.CartItemListView.as_view(), name='cartitem_list'),
    path('cart-items/create/', views.CartItemCreateView.as_view(), name='cartitem_create'),
    path('cart-items/<int:pk>/edit/', views.CartItemUpdateView.as_view(), name='cartitem_update'),
    path('cart-items/<int:pk>/delete/', views.CartItemDeleteView.as_view(), name='cartitem_delete'),

    path('orders/', views.OrderListView.as_view(), name='order_list'),
    path('orders/create/', views.OrderCreateView.as_view(), name='order_create'),
    path('orders/<int:pk>/edit/', views.OrderUpdateView.as_view(), name='order_update'),
    path('orders/<int:pk>/delete/', views.OrderDeleteView.as_view(), name='order_delete'),

    path('order-items/', views.OrderItemListView.as_view(), name='orderitem_list'),
    path('order-items/create/', views.OrderItemCreateView.as_view(), name='orderitem_create'),
    path('order-items/<int:pk>/edit/', views.OrderItemUpdateView.as_view(), name='orderitem_update'),
    path('order-items/<int:pk>/delete/', views.OrderItemDeleteView.as_view(), name='orderitem_delete'),
]
