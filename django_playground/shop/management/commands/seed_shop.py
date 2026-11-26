from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Product

PRODUCTS = [
    ("canvas-tote", "Canvas Tote", "Carry", "A sturdy cotton tote with an inside pocket.", "18.00"),
    ("stoneware-mug", "Stoneware Mug", "Kitchen", "A glazed ceramic mug for your morning coffee.", "14.00"),
    ("pocket-notebook", "Pocket Notebook", "Desk", "A compact notebook with 80 lined pages.", "8.00"),
    ("desk-lamp", "Desk Lamp", "Desk", "A compact task lamp with an adjustable shade.", "38.00"),
]


class Command(BaseCommand):
    help = "Create or refresh the playground catalog without duplicating products."

    @transaction.atomic
    def handle(self, *args, **options):
        for slug, name, category, description, price in PRODUCTS:
            Product.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "category": category, "description": description, "price": price},
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(PRODUCTS)} products."))
