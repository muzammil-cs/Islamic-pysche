from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/browsable-auth/', include('rest_framework.urls')), # Browsable API auth
    path('api/auth/', include('dj_rest_auth.urls')),
    path('api/auth/registration/', include('dj_rest_auth.registration.urls')),
    path('api/users/', include('users.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/content/', include('content.urls')),
    path('api/assessments/', include('assessments.urls')),
    path('api/wellness/', include('wellness.urls')),
    path('api/programs/', include('programs.urls')),
]
