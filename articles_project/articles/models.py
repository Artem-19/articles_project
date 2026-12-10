from django.db import models


class Article(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    author = models.CharField('Автор', max_length=100)
    content = models.TextField('Текст публикации')
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Изменено', auto_now=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.title
