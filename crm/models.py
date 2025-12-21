from django.db import models
from django.core.exceptions import ValidationError
import re

class Customer(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.phone:
            phone_pattern = r'^(\+\d{1,3}[\d\s\-]{7,}|\d{3}-\d{3}-\d{4})$'
            if not re.match(phone_pattern, self.phone):
                raise ValidationError({'phone': 'Invalid phone format. Use +1234567890 or 123-456-7890'})

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.price <= 0:
            raise ValidationError({'price': 'Price must be positive'})
        if self.stock < 0:
            raise ValidationError({'stock': 'Stock cannot be negative'})

    def __str__(self):
        return self.name

class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    products = models.ManyToManyField(Product, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    order_date = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate_total(self):
        return sum(p.price for p in self.products.all())

    def __str__(self):
        return f"Order {self.id} - {self.customer.name}"
