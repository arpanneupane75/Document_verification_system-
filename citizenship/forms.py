from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, CitizenshipDetail


class UserRegistrationForm(UserCreationForm):
    """Form for user registration with password confirmation."""

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Last Name'}),
        }
    password1 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'autocomplete': 'new-password', 'placeholder': 'Enter Password'}))
    password2 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'autocomplete': 'new-password', 'placeholder': 'Confirm Password'}))


class LoginForm(AuthenticationForm):
    """Form for user login."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class CitizenshipDetailForm(forms.ModelForm):
    """Form for creating/updating CitizenshipDetail instances."""

    class Meta:
        model = CitizenshipDetail
        fields = [
            'number', 'name1', 'gender', 'place1', 'permanent1', 'birth1', 'father', 'cititype1',
            'fatheradd', 'mother', 'cititype2', 'motheradd', 'name2', 'birth2', 'place2',
            'permanent2', 'issue'
        ]
        # Optional: You can use widgets to customize the form further
        widgets = {
            'birth1': forms.DateInput(attrs={'type': 'date'}),  # Specific date input for birth1
            'birth2': forms.DateInput(attrs={'type': 'date'}),  # And for birth2
            'issue': forms.DateInput(attrs={'type': 'date'}),  # And for the issue date
        }


class CitizenshipForm(forms.Form):
    front_photo = forms.ImageField(required=True)
    back_photo = forms.ImageField(required=True)