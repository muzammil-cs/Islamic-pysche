from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from .managers import CustomUserManager

class User(AbstractUser):
    class Language(models.TextChoices):
        ENGLISH = 'en', _('English')
        URDU = 'ur', _('Urdu')
        ARABIC = 'ar', _('Arabic')

    class Gender(models.TextChoices):
        MALE = 'M', _('Male')
        FEMALE = 'F', _('Female')
        PREFER_NOT_TO_SAY = 'X', _('Prefer not to say')

    class AgeGroup(models.TextChoices):
        UNDER_18 = '18-', _('Under 18')
        AGE_18_24 = '18-24', _('18-24')
        AGE_25_34 = '25-34', _('25-34')
        AGE_35_44 = '35-44', _('35-44')
        AGE_45_PLUS = '45+', _('45+')

    username = None  # Remove username field
    email = models.EmailField(_('email address'), unique=True)

    # Core Profile
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=1,
        choices=Gender.choices,
        default=Gender.PREFER_NOT_TO_SAY,
    )
    language_preference = models.CharField(
        max_length=2,
        choices=Language.choices,
        default=Language.ENGLISH,
    )
    age_group = models.CharField(
        max_length=10,
        choices=AgeGroup.choices,
        null=True, 
        blank=True
    )
    
    # Consent & Flags
    has_accepted_tos = models.BooleanField(default=False)
    has_accepted_privacy_policy = models.BooleanField(default=False)
    
    # Meta
    is_verified = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email
