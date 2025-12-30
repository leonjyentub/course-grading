from django.contrib import admin
from .models import GradePolicy, GradeRecord

@admin.register(GradePolicy)
class GradePolicyAdmin(admin.ModelAdmin):
    list_display = ('course', 'weight_usual', 'weight_midterm', 'weight_final')

@admin.register(GradeRecord)
class GradeRecordAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'total_score')
    readonly_fields = ('total_score',)
