from django.db import models
from decimal import Decimal

# Create your models here.

class Tea(models.Model):
    name = models.CharField(max_length=255, verbose_name="茶叶名称")
    category = models.CharField(max_length=100, verbose_name="茶叶种类")
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="进价")
    sales_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="售价")
    stock_quantity = models.IntegerField(default=0, verbose_name="库存数量")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "茶叶"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.name

