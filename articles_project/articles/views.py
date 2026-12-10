from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from .forms import ArticleForm
from .models import Article


@require_http_methods(['GET', 'HEAD'])
def article_list(request):
    return render(request, 'articles/list.html', {'articles': Article.objects.all()})


@require_http_methods(['GET', 'POST'])
def article_create(request):
    form = ArticleForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('article_list')
    return render(request, 'articles/form.html', {
        'form': form, 'heading': 'Новая публикация', 'button': 'Опубликовать',
    })


@require_http_methods(['GET', 'POST'])
def article_edit(request, id):
    article = get_object_or_404(Article, pk=id)
    form = ArticleForm(request.POST if request.method == 'POST' else None, instance=article)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('article_list')
    return render(request, 'articles/form.html', {
        'form': form, 'heading': 'Редактирование публикации', 'button': 'Сохранить изменения',
    })
