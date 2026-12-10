import json
from django.test import Client, TestCase
from django.urls import reverse
from .models import Article


class ArticleTests(TestCase):
    def setUp(self):
        self.data = {'title': 'Первая статья', 'author': 'Автор', 'content': 'Текст статьи'}

    def test_list_and_create(self):
        self.assertEqual(self.client.get('/articles').status_code, 200)
        self.assertEqual(self.client.get('/articles/create').status_code, 200)
        response = self.client.post('/articles/create', self.data)
        self.assertRedirects(response, '/articles')
        self.assertEqual(Article.objects.count(), 1)
        self.assertContains(self.client.get('/articles'), self.data['title'])

    def test_edit(self):
        article = Article.objects.create(**self.data)
        url = reverse('article_edit', args=[article.pk])
        self.assertContains(self.client.get(url), self.data['title'])
        self.assertRedirects(self.client.post(url, {**self.data, 'title': 'Новый заголовок'}), '/articles')
        article.refresh_from_db()
        self.assertEqual(article.title, 'Новый заголовок')
        self.assertEqual(Article.objects.count(), 1)

    def test_invalid_form(self):
        response = self.client.post('/articles/create', {'title': '  ', 'author': '', 'content': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(Article.objects.count(), 0)

    def test_api_create_list_edit(self):
        response = self.client.post('/api/articles', json.dumps(self.data), content_type='application/json')
        self.assertEqual(response.status_code, 201)
        url = response['Location']
        self.assertEqual(self.client.get(url).json()['title'], self.data['title'])
        self.assertEqual(len(self.client.get('/api/articles').json()), 1)
        response = self.client.patch(url, json.dumps({'title': 'Изменено'}), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], 'Изменено')
        self.assertEqual(response.json()['content'], self.data['content'])
        response = self.client.put(url, json.dumps(self.data), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], self.data['title'])

    def test_api_invalid_data(self):
        for data in ['{', '[]', '{}', '{"title": 123}']:
            with self.subTest(data=data):
                response = self.client.post('/api/articles', data, content_type='application/json')
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post('/api/articles', self.data).status_code, 415)
        self.assertEqual(Article.objects.count(), 0)

    def test_not_found_and_methods(self):
        self.assertEqual(self.client.get('/articles/999/edit').status_code, 404)
        self.assertEqual(self.client.get('/api/articles/999').status_code, 404)
        self.assertEqual(self.client.delete('/api/articles').status_code, 405)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        payload = json.dumps(self.data)
        self.assertEqual(client.post('/api/articles', payload, content_type='application/json').status_code, 403)
        client.get('/api/articles')
        token = client.cookies['csrftoken'].value
        self.assertEqual(client.post('/api/articles', payload, content_type='application/json', HTTP_X_CSRFTOKEN=token).status_code, 201)
