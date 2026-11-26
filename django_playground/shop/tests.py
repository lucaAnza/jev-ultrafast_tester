from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse

from .models import Product


class ShopTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_shop", stdout=StringIO())

    def add_tote(self):
        return self.client.post(reverse("add", args=["canvas-tote"]), follow=True)

    def test_seed_is_repeatable(self):
        call_command("seed_shop", stdout=StringIO())
        self.assertEqual(Product.objects.count(), 4)

    def test_add_product_validates_price_and_preserves_existing_product(self):
        product = {"name": "Glass Bottle", "category": "Kitchen", "description": "A reusable bottle."}
        output = StringIO()
        with self.assertRaisesRegex(CommandError, "Price must be zero or greater"):
            call_command("add_product", **product, price="-1.00", stdout=output)
        with self.assertRaisesRegex(CommandError, "decimal places"):
            call_command("add_product", **product, price="1.234", stdout=output)
        self.assertFalse(Product.objects.filter(slug="glass-bottle").exists())

        call_command("add_product", **product, price="12.50", stdout=output)
        with self.assertRaisesRegex(CommandError, "already exists"):
            call_command("add_product", **product, price="99.00", stdout=output)

        self.assertIn("/products/glass-bottle/", output.getvalue())
        response = self.client.get(reverse("catalog"))
        self.assertContains(response, "Glass Bottle")
        self.assertContains(response, "$12.50")

    def test_shipping_link_points_to_returns(self):
        self.assertContains(self.client.get(reverse("catalog")), '<a href="/returns/">Shipping</a>')
        self.assertContains(self.client.get(reverse("returns")), "<h1>Returns</h1>")
        self.assertContains(self.client.get(reverse("shipping")), "<h1>Shipping</h1>")

    def test_cart_update_discards_new_quantity_but_remove_works(self):
        self.assertContains(self.add_tote(), "Total $18.00")
        response = self.client.post(reverse("update_quantity", args=["canvas-tote"]), {"quantity": 2}, follow=True)
        self.assertContains(response, "Total $18.00")
        self.assertEqual(self.client.session["cart"]["canvas-tote"], 1)
        response = self.client.post(reverse("remove", args=["canvas-tote"]), follow=True)
        self.assertContains(response, "Your cart is empty.")

    def test_checkout_accepts_short_zip_but_rejects_invalid_email(self):
        self.add_tote()
        checkout = reverse("checkout")
        response = self.client.post(checkout, {"email": "invalid", "zip_code": "12345"})
        self.assertContains(response, "Enter a valid email address.")
        self.assertEqual(self.client.session["cart"]["canvas-tote"], 1)

        response = self.client.post(checkout, {"email": "tester@example.test", "zip_code": "1234"}, follow=True)
        self.assertContains(response, "<h1>Order confirmed</h1>")
        self.assertNotIn("cart", self.client.session)

    def test_product_and_normal_checkout(self):
        response = self.client.get(reverse("product", args=["canvas-tote"]))
        self.assertContains(response, "<h1>Canvas Tote</h1>")
        self.assertContains(response, "Add to cart")
        self.add_tote()
        checkout = reverse("checkout")
        self.assertContains(self.client.get(checkout), "Enter a 5-digit US ZIP code.")
        response = self.client.post(checkout, {"email": "tester@example.test", "zip_code": "12345"}, follow=True)
        self.assertContains(response, "<h1>Order confirmed</h1>")
