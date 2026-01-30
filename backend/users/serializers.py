from dj_rest_auth.registration.serializers import RegisterSerializer as BaseRegisterSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 
                  'date_of_birth', 'gender', 'language_preference',
                  'has_accepted_tos', 'has_accepted_privacy_policy']
        read_only_fields = ['id']

class RegisterSerializer(BaseRegisterSerializer):
    # BaseRegisterSerializer already has username (optional), email, password1, password2
    # We add our custom fields
    username = serializers.CharField(required=False, allow_blank=True)
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)
    date_of_birth = serializers.DateField(required=False)
    gender = serializers.CharField(required=False)
    language_preference = serializers.CharField(required=False)
    has_accepted_tos = serializers.BooleanField(required=False)
    has_accepted_privacy_policy = serializers.BooleanField(required=False)

    def custom_signup(self, request, user):
        user.first_name = self.validated_data.get('first_name', '')
        user.last_name = self.validated_data.get('last_name', '')
        user.date_of_birth = self.validated_data.get('date_of_birth')
        user.gender = self.validated_data.get('gender', 'X')
        user.language_preference = self.validated_data.get('language_preference', 'en')
        user.has_accepted_tos = self.validated_data.get('has_accepted_tos', False)
        user.has_accepted_privacy_policy = self.validated_data.get('has_accepted_privacy_policy', False)
        user.save()
