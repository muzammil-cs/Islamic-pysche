from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AssessmentViewSet, AssessmentResultViewSet

router = DefaultRouter()
router.register(r'list', AssessmentViewSet)
router.register(r'results', AssessmentResultViewSet, basename='assessment-result')

urlpatterns = [
    path('', include(router.urls)),
]
