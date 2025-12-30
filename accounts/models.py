from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    ADMIN = 'ADMIN'
    TEACHER = 'TEACHER'
    STUDENT = 'STUDENT'
    
    ROLE_CHOICES = [
        (ADMIN, _('管理者')),
        (TEACHER, _('教師')),
        (STUDENT, _('學生')),
    ]
    
    role = models.CharField(verbose_name=_('角色'), max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    display_name = models.CharField(verbose_name=_('顯示名稱'), max_length=100, blank=True)
    avatar = models.ImageField(verbose_name=_('頭像'), upload_to='avatars/', null=True, blank=True)

    class Meta:
        verbose_name = _('使用者')
        verbose_name_plural = _('使用者')

    def __str__(self):
        return self.display_name or self.username
