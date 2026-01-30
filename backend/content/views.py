from rest_framework import viewsets, permissions
from .models import Article, Dua, Reflection
from .serializers import ArticleSerializer, DuaSerializer, ReflectionSerializer

class ArticleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Article.objects.filter(status=Article.Status.PUBLISHED)
    serializer_class = ArticleSerializer
    permission_classes = [permissions.AllowAny]

class DuaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Dua.objects.all()
    serializer_class = DuaSerializer
    permission_classes = [permissions.AllowAny]

class ReflectionViewSet(viewsets.ModelViewSet):
    serializer_class = ReflectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Reflection.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
