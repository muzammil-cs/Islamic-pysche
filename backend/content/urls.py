from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ArticleViewSet, DuaViewSet, ReflectionViewSet

router = DefaultRouter()
router.register(r'articles', ArticleViewSet)
router.register(r'duas', DuaViewSet)
router.register(r'reflections', ReflectionViewSet, basename='reflection')

urlpatterns = [
    path('', include(router.urls)),
]
