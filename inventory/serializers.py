from rest_framework import serializers
from django.db import transaction
from .models import Tea, Order, OrderItem, Customer

class TeaSerializer(serializers.ModelSerializer):
    cost_price = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)
    sales_price = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)

    class Meta:
        model = Tea
        fields = ['id', 'name', 'category', 'cost_price', 'sales_price', 'stock_quantity', 'created_at']
        read_only_fields = ['id', 'created_at']

class OrderItemSerializer(serializers.ModelSerializer):
    tea_id = serializers.PrimaryKeyRelatedField(queryset=Tea.objects.all(), source='tea')
    tea_name = serializers.CharField(source='tea.name', read_only=True)
    price_at_sale = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)

    class Meta:
        model = OrderItem
        fields = ['tea_id', 'tea_name', 'quantity', 'price_at_sale']


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'phone', 'note', 'created_at']
        read_only_fields = ['id', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)
    actual_received = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)
    # Return nested customer object for responses
    customer = serializers.SerializerMethodField(read_only=True)
    # Accept customer_id on write (create/update)
    customer_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = Order
        fields = ['id', 'order_no', 'customer', 'customer_id', 'total_amount', 'actual_received', 'payment_method', 'note', 'items', 'created_at', 'status', 'voided_at', 'void_reason', 'voided_by']
        read_only_fields = ['id', 'order_no', 'created_at', 'status', 'voided_at', 'void_reason', 'voided_by']

    def get_customer(self, obj):
        if not obj.customer_id:
            return None
        try:
            customer = Customer.objects.get(pk=obj.customer_id)
        except Customer.DoesNotExist:
            return None
        return CustomerSerializer(customer).data

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        
        with transaction.atomic():
            order = Order.objects.create(**validated_data)
            
            for item_data in items_data:
                tea = item_data['tea']
                quantity = item_data['quantity']
                
                # Check for negative quantity
                if quantity <= 0:
                     raise serializers.ValidationError(f"销售数量必须大于0: {tea.name}")

                # Reload tea to get fresh stock and lock it
                # select_for_update() ensures we handle concurrent orders correctly
                try:
                    tea_obj = Tea.objects.select_for_update().get(pk=tea.id)
                except Tea.DoesNotExist:
                     raise serializers.ValidationError(f"茶叶不存在")

                if tea_obj.stock_quantity < quantity:
                    raise serializers.ValidationError(f"库存不足: {tea_obj.name} (剩余: {tea_obj.stock_quantity}, 需要: {quantity})")
                
                tea_obj.stock_quantity -= quantity
                tea_obj.save()
                
                OrderItem.objects.create(order=order, **item_data)
                
        return order

class OrderUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['note']
