from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import Note,Category, Tag
from ckeditor.widgets import CKEditorWidget



class RegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']




class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content', 'category', 'tags']
        widgets = {
            "content": CKEditorWidget()
        }



    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.SelectMultiple(attrs={
            'class': 'border rounded w-full p-2',
            'size': '5',  # show 5 rows
        }),
        required=False
    )

from .models import Category, Tag


class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ['name']


class TagForm(forms.ModelForm):

    class Meta:
        model = Tag
        fields = ['name']