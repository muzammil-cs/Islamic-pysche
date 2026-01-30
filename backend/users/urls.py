from django.urls import path
from .views import RegisterView, ManageUserView, DashboardView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('me/', ManageUserView.as_view(), name='me'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
]
