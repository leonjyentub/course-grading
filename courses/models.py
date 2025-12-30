from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class Course(models.Model):
    code = models.CharField(verbose_name=_('課程代碼'), max_length=20, unique=True)
    name = models.CharField(verbose_name=_('課程名稱'), max_length=200)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'TEACHER'},
        related_name='teaching_courses',
        verbose_name=_('授課教師')
    )
    created_at = models.DateTimeField(verbose_name=_('建立時間'), auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name=_('更新時間'), auto_now=True)

    class Meta:
        verbose_name = _('課程')
        verbose_name_plural = _('課程')

    def __str__(self):
        return f"[{self.code}] {self.name}"

class Enrollment(models.Model):
    ENROLLED = 'ENROLLED'
    DROPPED = 'DROPPED'
    
    STATUS_CHOICES = [
        (ENROLLED, _('已選課')),
        (DROPPED, _('已退選')),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments', verbose_name=_('課程'))
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'STUDENT'},
        related_name='enrollments',
        verbose_name=_('學生')
    )
    status = models.CharField(verbose_name=_('狀態'), max_length=10, choices=STATUS_CHOICES, default=ENROLLED)
    created_at = models.DateTimeField(verbose_name=_('選課時間'), auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name=_('更新時間'), auto_now=True)

    class Meta:
        verbose_name = _('選課紀錄')
        verbose_name_plural = _('選課紀錄')
        constraints = [
            models.UniqueConstraint(fields=['course', 'student'], name='unique_enrollment')
        ]

    def __str__(self):
        return f"{self.student} - {self.course} ({self.get_status_display()})"
