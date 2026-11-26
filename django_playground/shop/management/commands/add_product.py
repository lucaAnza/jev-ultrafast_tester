from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.urls import reverse
from django.utils.text import slugify

from shop.models import Product


class Command(BaseCommand):
    help = "Add a product to the shop catalog."

    def add_arguments(self, parser):
        parser.add_argument("--name", required=True)
        parser.add_argument("--category", required=True)
        parser.add_argument("--description", required=True)
        parser.add_argument("--price", required=True, help="Price in USD, for example 12.50.")
        parser.add_argument("--slug", help="Product URL name. Defaults to the slugified product name.")

    def handle(self, *args, **options):
        name = options["name"].strip()
        slug = options["slug"].strip() if options["slug"] is not None else slugify(name)[:50].rstrip("-_")
        product = Product(
            slug=slug,
            name=name,
            category=options["category"].strip(),
            description=options["description"].strip(),
            price=options["price"].strip(),
        )
        try:
            product.full_clean(validate_unique=False)
        except ValidationError as error:
            details = "; ".join(f"{field}: {', '.join(messages)}" for field, messages in error.message_dict.items())
            raise CommandError(details) from error
        if product.price < 0:
            raise CommandError("Price must be zero or greater.")

        product, created = Product.objects.get_or_create(
            slug=product.slug,
            defaults={
                "name": product.name,
                "category": product.category,
                "description": product.description,
                "price": product.price,
            },
        )
        if not created:
            raise CommandError(f"A product with slug '{product.slug}' already exists. Use a different --slug.")
        self.stdout.write(self.style.SUCCESS(f"Added {product.name}. {reverse('product', args=[product.slug])}"))
