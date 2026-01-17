from rest_framework import serializers
from .models import Tea

class TeaSerializer(serializers.ModelSerializer):
    cost_price = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)
    sales_price = serializers.DecimalField(max_digits=10, decimal_places=2, coerce_to_string=True)

    class Meta:
        model = Tea
        fields = ['id', 'name', 'category', 'cost_price', 'sales_price', 'stock_quantity', 'created_at']
        read_only_fields = ['id', 'created_at']
