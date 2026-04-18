from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class Post(models.Model):
    title = models.CharField("Заголовок", max_length=255)
    description = models.TextField("Описание")
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")

    likes_count = models.PositiveIntegerField("Количество лайков", default=0)
    comments_count = models.PositiveIntegerField("Количество комментариев", default=0)

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"

    def __str__(self):
        return self.title


class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name="Пост")

    def __str__(self):
        return f"{self.user} - {self.post}"

    class Meta:
        unique_together = ("user", "post")
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name="Пост")
    content = models.TextField("Содержание")

    def __str__(self):
        return f"{self.user} - {self.post}"

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"