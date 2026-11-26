from django import forms
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Product


class CheckoutForm(forms.Form):
    email = forms.EmailField(label="Email address")
    # Deliberate playground defect: the advertised five-digit format is never checked.
    zip_code = forms.CharField(
        label="Shipping ZIP code",
        max_length=5,
        help_text="Enter a 5-digit US ZIP code.",
        widget=forms.TextInput(attrs={"inputmode": "numeric", "placeholder": "12345"}),
    )


def render_shop(request, page, **context):
    return render(
        request, f"shop/{page}.html", {"cart_count": sum(request.session.get("cart", {}).values()), **context}
    )


def cart_items(request):
    quantities = request.session.get("cart", {})
    return [
        {"product": item, "quantity": quantities[item.slug], "subtotal": item.price * quantities[item.slug]}
        for item in Product.objects.filter(slug__in=quantities).order_by("name")
    ]


def catalog(request):
    return render_shop(request, "catalog", products=Product.objects.order_by("name"))


def product(request, slug):
    return render_shop(request, "product", product=get_object_or_404(Product, slug=slug))


@require_POST
def add(request, slug):
    item = get_object_or_404(Product, slug=slug)
    quantities = request.session.get("cart", {})
    quantities[item.slug] = min(99, quantities.get(item.slug, 0) + 1)
    request.session["cart"] = quantities
    return redirect("cart")


def cart(request):
    items = cart_items(request)
    return render_shop(request, "cart", items=items, total=sum(item["subtotal"] for item in items))


@require_POST
def update_quantity(request, slug):
    get_object_or_404(Product, slug=slug)
    # Deliberate playground defect: the submitted quantity is discarded.
    return redirect("cart")


@require_POST
def remove(request, slug):
    quantities = request.session.get("cart", {})
    quantities.pop(slug, None)
    request.session["cart"] = quantities
    return redirect("cart")


def checkout(request):
    items = cart_items(request)
    if not items:
        return redirect("cart")
    form = CheckoutForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        request.session.pop("cart", None)
        request.session["order_confirmed"] = True
        return redirect("confirmation")
    return render_shop(request, "checkout", form=form, total=sum(item["subtotal"] for item in items))


def confirmation(request):
    if not request.session.get("order_confirmed"):
        return redirect("catalog")
    return render_shop(request, "confirmation")


def shipping(request):
    return render_shop(request, "policy", title="Shipping", detail="Standard US shipping takes 3–5 business days.")


def returns(request):
    return render_shop(request, "policy", title="Returns", detail="Unused items can be returned within 30 days.")
