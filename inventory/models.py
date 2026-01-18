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

class Order(models.Model):
    PAYMENT_METHODS = (
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
        ('cash', '现金'),
        ('other', '其他'),
    )

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('voided', 'Voided'),
        ('deleted', 'Deleted'),
    )

    order_no = models.CharField(max_length=50, unique=True, editable=False, verbose_name="订单编号")
    customer_id = models.IntegerField(null=True, blank=True, verbose_name="客户ID")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="订单总额")
    actual_received = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="实收金额")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, default='wechat', verbose_name="支付方式")
    note = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    # Voiding / audit fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="状态")
    voided_at = models.DateTimeField(blank=True, null=True, verbose_name="作废时间")
    void_reason = models.TextField(blank=True, null=True, verbose_name="作废原因")
    voided_by = models.IntegerField(blank=True, null=True, verbose_name="作废人ID")

    class Meta:
        verbose_name = "销售订单"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.order_no

    def save(self, *args, **kwargs):
        if not self.order_no:
            import datetime
            import random
            today = datetime.date.today().strftime('%Y%m%d')
            # A simple way to generate unique ID: Timestamp + Random or Sequence
            # For simplicity in this env, using Random suffix to minimize race condition logic in DB
            suffix = random.randint(1000, 9999)
            self.order_no = f"ORD{today}{suffix}"
            # In production, you might want to check for collision loop
        super().save(*args, **kwargs)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="订单")
    tea = models.ForeignKey(Tea, on_delete=models.PROTECT, verbose_name="茶叶")
    quantity = models.IntegerField(default=1, verbose_name="销售数量")
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="销售单价")

    class Meta:
        verbose_name = "订单详情"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.order.order_no} - {self.tea.name}"


class Customer(models.Model):
    name = models.CharField(max_length=100, verbose_name="客户姓名")
    phone = models.CharField(max_length=30, blank=True, verbose_name="手机号")
    note = models.TextField(blank=True, null=True, verbose_name="备注")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "客户"
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.phone})"

