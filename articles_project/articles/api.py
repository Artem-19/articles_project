import json
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods
from .forms import ArticleForm
from .models import Article


def serialize(article):
    return {
        'id': article.pk,
        'title': article.title,
        'author': article.author,
        'content': article.content,
        'created_at': article.created_at.isoformat(),
        'updated_at': article.updated_at.isoformat(),
    }


def error(message, status):
    return JsonResponse({'error': message}, status=status)


def save_article(request, article=None):
    if request.content_type != 'application/json':
        return error('Ожидается Content-Type: application/json', 415)
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return error('Некорректный JSON', 400)
    if not isinstance(data, dict):
        return error('Ожидается JSON-объект', 400)

    fields = ('title', 'author', 'content')
    if any(key not in fields for key in data):
        return error('Неизвестное поле', 400)
    if any(not isinstance(value, str) for value in data.values()):
        return error('Значения полей должны быть строками', 400)
    if request.method == 'PATCH':
        data = {**{field: getattr(article, field) for field in fields}, **data}

    form = ArticleForm(data, instance=article)
    if not form.is_valid():
        return JsonResponse({'errors': form.errors.get_json_data()}, status=400)
    saved = form.save()
    response = JsonResponse(serialize(saved), status=201 if article is None else 200,
                            json_dumps_params={'ensure_ascii': False})
    if article is None:
        from django.urls import reverse
        response['Location'] = reverse('api_detail', args=[saved.pk])
    return response


@ensure_csrf_cookie
@require_http_methods(['GET', 'HEAD', 'POST'])
def article_collection(request):
    if request.method == 'POST':
        return save_article(request)
    return JsonResponse([serialize(a) for a in Article.objects.all()], safe=False,
                        json_dumps_params={'ensure_ascii': False})


@ensure_csrf_cookie
@require_http_methods(['GET', 'HEAD', 'PUT', 'PATCH'])
def article_detail(request, id):
    article = Article.objects.filter(pk=id).first()
    if article is None:
        return error('Публикация не найдена', 404)
    if request.method in ('PUT', 'PATCH'):
        return save_article(request, article)
    return JsonResponse(serialize(article), json_dumps_params={'ensure_ascii': False})