from django import forms
from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'author', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Название публикации'}),
            'author': forms.TextInput(attrs={'placeholder': 'Имя автора'}),
            'content': forms.Textarea(attrs={'rows': 9, 'placeholder': 'Напишите текст статьи'}),
        }
