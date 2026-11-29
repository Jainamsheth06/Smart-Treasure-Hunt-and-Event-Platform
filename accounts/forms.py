from django import forms
from django.contrib.auth.models import User
from .models import UserProfile
from .email_validator import validate_email_server

class UserRegisterForm(forms.ModelForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'name@example.com'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Create password'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Confirm password'}))
    role = forms.ChoiceField(choices=UserProfile.ROLE_CHOICES, initial='participant', widget=forms.Select(attrs={'class': 'form-input'}))
    team_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Team Name (Optional)'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Choose username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists. Please sign in or use another email.")

        is_valid, err_msg = validate_email_server(email)
        if not is_valid:
            raise forms.ValidationError(err_msg)
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose another username.")
        return username

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

class UserLoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Username or Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input', 'placeholder': 'Password'}))

    def clean(self):
        cleaned_data = super().clean()
        identifier = (cleaned_data.get('username') or '').strip()
        # If user entered an email, resolve to their username
        if '@' in identifier:
            matched_user = User.objects.filter(email__iexact=identifier).first()
            if matched_user:
                cleaned_data['username'] = matched_user.username
        return cleaned_data

class UserProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'First Name'}))
    last_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-input', 'placeholder': 'name@example.com'}))

    class Meta:
        model = UserProfile
        fields = ['phone', 'team_name', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-input', 'placeholder': '+91 98765 43210'}),
            'team_name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Team or Organization Name'}),
            'bio': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Tell us about yourself or your organization...'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if self.instance and hasattr(self.instance, 'user'):
            if User.objects.filter(email__iexact=email).exclude(pk=self.instance.user.pk).exists():
                raise forms.ValidationError("This email address is already in use by another account.")

        is_valid, err_msg = validate_email_server(email)
        if not is_valid:
            raise forms.ValidationError(err_msg)
        return email

