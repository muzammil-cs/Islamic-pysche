from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProgramViewSet, EnrollmentViewSet

router = DefaultRouter()
router.register(r'catalog', ProgramViewSet, basename='program')
router.register(r'my-enrollments', EnrollmentViewSet, basename='enrollment')

urlpatterns = [
    path('', include(router.urls)),
]
