from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Task, Category
from django.utils import timezone

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'color', 'created_at']

class TaskSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.CharField(write_only=True, required=False, allow_null=True)
    is_overdue = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'due_date', 'completed_at', 'created_at', 'updated_at',
            'user', 'category', 'category_id', 'is_overdue'
        ]
        read_only_fields = ['created_at', 'updated_at', 'user']
    
    def create(self, validated_data):
        category_id = validated_data.pop('category_id', None)
        request = self.context.get('request')
        
        if request and hasattr(request, 'user'):
            validated_data['user'] = request.user
        
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
                validated_data['category'] = category
            except Category.DoesNotExist:
                pass
        
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        category_id = validated_data.pop('category_id', None)
        
        if category_id is not None:
            if category_id:
                try:
                    category = Category.objects.get(id=category_id)
                    instance.category = category
                except Category.DoesNotExist:
                    instance.category = None
            else:
                instance.category = None
        
        # Если задача завершена, устанавливаем время завершения
        if validated_data.get('status') == 'completed' and instance.status != 'completed':
            validated_data['completed_at'] = timezone.now()
        elif validated_data.get('status') != 'completed' and instance.status == 'completed':
            validated_data['completed_at'] = None
        
        return super().update(instance, validated_data)

class TaskCreateSerializer(serializers.ModelSerializer):
    category_id = serializers.CharField(required=False, allow_null=True)
    
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'category_id']
    
    def create(self, validated_data):
        request = self.context.get('request')
        
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            validated_data['user'] = request.user
        
        category_id = validated_data.pop('category_id', None)
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
                validated_data['category'] = category
            except Category.DoesNotExist:
                pass
        
        return Task.objects.create(**validated_data)