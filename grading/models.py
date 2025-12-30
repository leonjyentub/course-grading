from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from courses.models import Course, Enrollment

class GradePolicy(models.Model):
    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name='grade_policy', verbose_name=_('課程'))
    weight_usual = models.PositiveIntegerField(verbose_name=_('平時成績權重'), default=30)
    weight_midterm = models.PositiveIntegerField(verbose_name=_('期中成績權重'), default=30)
    weight_final = models.PositiveIntegerField(verbose_name=_('期末成績權重'), default=40)

    def clean(self):
        if (self.weight_usual + self.weight_midterm + self.weight_final) != 100:
            raise ValidationError(_("權重總和必須為 100。"))

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
        # Trigger recalculation for all records in this course
        for record in GradeRecord.objects.filter(enrollment__course=self.course):
            record.save()

    class Meta:
        verbose_name = _('成績配分比例')
        verbose_name_plural = _('成績配分比例')

    def __str__(self):
        return f"{self.course} - {_('配分')}: {self.weight_usual}/{self.weight_midterm}/{self.weight_final}"

class GradeRecord(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name='grade_record', verbose_name=_('選課紀錄'))
    usual_score = models.FloatField(verbose_name=_('平時成績'), null=True, blank=True)
    midterm_score = models.FloatField(verbose_name=_('期中成績'), null=True, blank=True)
    final_score = models.FloatField(verbose_name=_('期末成績'), null=True, blank=True)
    total_score = models.FloatField(verbose_name=_('學期總成績'), null=True, blank=True)

    def calculate_total(self):
        try:
            policy = self.enrollment.course.grade_policy
        except GradePolicy.DoesNotExist:
            return None
        
        wu = self.usual_score or 0
        wm = self.midterm_score or 0
        wf = self.final_score or 0
        
        total = (
            wu * policy.weight_usual / 100 +
            wm * policy.weight_midterm / 100 +
            wf * policy.weight_final / 100
        )
        return round(total, 2)

    def save(self, *args, **kwargs):
        self.total_score = self.calculate_total()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = _('成績紀錄')
        verbose_name_plural = _('成績紀錄')

    def __str__(self):
        return f"{self.enrollment} - {_('總分')}: {self.total_score}"
