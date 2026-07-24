from rest_framework import serializers
from .models import Task, Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class TaskSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source='category', read_only=True)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), write_only=True, required=False, allow_null=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'description', 'priority', 'status', 
            'category', 'category_detail', 'tags', 'due_date', 
            'completed', 'completion_percentage', 'created_at', 'updated_at'
        )

    def validate(self, data):
        # Additional custom schema validations
        if data.get('completion_percentage', 0) < 0 or data.get('completion_percentage', 0) > 100:
            raise serializers.ValidationError({"completion_percentage": "Percentage must be between 0 and 100."})
        return data
