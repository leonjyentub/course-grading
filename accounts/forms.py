from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User

class StudentRegistrationForm(UserCreationForm):
    display_name = forms.CharField(max_length=100, required=True, help_text="This name will be displayed to teachers.")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('display_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.STUDENT
        if commit:
            user.save()
        return user

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['display_name', 'avatar', 'email']
        widgets = {
            'display_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }
