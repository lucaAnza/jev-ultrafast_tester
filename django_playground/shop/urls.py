from django.urls import path

from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("products/<slug:slug>/", views.product, name="product"),
    path("products/<slug:slug>/add/", views.add, name="add"),
    path("cart/", views.cart, name="cart"),
    path("cart/<slug:slug>/update/", views.update_quantity, name="update_quantity"),
    path("cart/<slug:slug>/remove/", views.remove, name="remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("order-confirmation/", views.confirmation, name="confirmation"),
    path("shipping/", views.shipping, name="shipping"),
    path("returns/", views.returns, name="returns"),
]
