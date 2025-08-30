from django.db import models
from django.utils import timezone


class Sub(models.Model):
    email = models.EmailField()
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'USER {self.email} {self.name}'

    class Meta:
        verbose_name = 'MySub'
        verbose_name_plural = 'A lot of subs'