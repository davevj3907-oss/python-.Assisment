from django.db import models
from django.db import models

class Restaurant(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class MenuItem(models.Model):

    CATEGORY_CHOICES = [
        ('Starter', 'Starter'),
        ('Main', 'Main'),
        ('Dessert', 'Dessert'),
        ('Beverage', 'Beverage'),
    ]

    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    available = models.BooleanField(default=True)
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.name


# Create your models here.
