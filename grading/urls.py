from django.urls import path
from . import views

app_name = 'grading'

urlpatterns = [
    path('policy/<int:course_id>/', views.GradePolicyUpdateView.as_view(), name='set_policy'),
    path('entry/<int:course_id>/', views.GradeEntryListView.as_view(), name='grade_entry'),
    path('update-record/<int:enrollment_id>/', views.update_grade, name='update_grade'),
    path('student/my-grades/', views.StudentGradesListView.as_view(), name='student_grades'),
]
