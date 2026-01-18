from rest_framework import serializers
from django.db import transaction
from .models import Tea, Order, OrderItem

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
        model = getattr(globals().get('Customer', None), '__class__', None) or None
        # We'll import Customer lazily to avoid circular import issues in editor; declare fields generically below if needed.
        # But to be safe, import directly if available.
        try:
            from .models import Customer as _Customer
            model = _Customer
        except Exception:
            model = None
        fields = ['id', 'name', 'phone', 'note', 'created_at']
        read_only_fields = ['id', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)
    actual_received = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)

    class Meta:
        model = Order
        fields = ['id', 'order_no', 'customer_id', 'total_amount', 'actual_received', 'payment_method', 'note', 'items', 'created_at']
        read_only_fields = ['id', 'order_no', 'created_at']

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
