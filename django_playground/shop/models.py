from django.db import models


class Product(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=60)
    description = models.TextField()
    price = models.DecimalField(max_digits=7, decimal_places=2)
