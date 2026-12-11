from django import forms
from django.contrib.auth import get_user_model

from .models import CustomerProfile

User = get_user_model()


class RegisterForm(forms.ModelForm):
    """Registration form for creating a new user with password confirmation."""

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter password'}),
        min_length=6,
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm password'}),
        label='Confirm Password',
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    """Form for updating CustomerProfile along with User's first_name."""

    name = forms.CharField(
        max_length=150,
        required=False,
        label='Name',
        widget=forms.TextInput(attrs={'placeholder': 'Your full name'}),
    )

    class Meta:
        model = CustomerProfile
        fields = ['phone', 'photo']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and getattr(self.instance, 'user_id', None):
            self.fields['name'].initial = self.instance.user.first_name

    def save(self, commit=True):
        profile = super().save(commit=False)
        if getattr(profile, 'user_id', None):
            profile.user.first_name = self.cleaned_data.get('name', '').strip()
            if commit:
                profile.user.save()
        if commit:
            profile.save()
        return profile
