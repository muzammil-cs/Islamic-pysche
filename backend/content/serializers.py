from rest_framework import serializers
from .models import Article, Category, Dua, Reflection

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

class ArticleSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    
    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'summary', 'content', 'category', 'status', 'created_at']

class DuaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dua
        fields = '__all__'

class ReflectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reflection
        fields = ['id', 'content', 'mood', 'created_at']
        read_only_fields = ['id', 'created_at', 'user']
