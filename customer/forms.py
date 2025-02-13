from django import forms
from django.contrib.auth.models import User
from . import models
from .models import ContactMessage
from django.core.exceptions import ValidationError
import re


def validate_custom_password(value):
    # Check for at least 1 capital letter
    if not re.search(r'[A-Z]', value):
        raise ValidationError("The password must contain at least one uppercase letter.")

    # Check for at least 6 characters
    if len(value) < 6:
        raise ValidationError("The password must be at least 6 characters long.")

    # Check for at least 1 digit
    if not re.search(r'[0-9]', value):
        raise ValidationError("The password must contain at least one digit.")

    # Check for at least 1 special character (you can customize this regex as needed)
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
        raise ValidationError("The password must contain at least one special character.")

class CustomerUserForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(),
        validators=[validate_custom_password]  # Add the custom password validation
    )

    class Meta:
        model=User
        fields=['first_name','last_name','username','password']
         

class CustomerForm(forms.ModelForm):
    class Meta:
        model=models.Customer
        fields=['address','mobile','profile_pic']

