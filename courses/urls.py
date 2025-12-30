from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('teacher/', views.TeacherCourseListView.as_view(), name='teacher_courses'),
    path('teacher/course/<int:pk>/students/', views.CourseStudentListView.as_view(), name='course_students'),
    path('student/browse/', views.StudentCourseListView.as_view(), name='student_courses'),
    path('student/enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
    path('student/drop/<int:enrollment_id>/', views.drop_course, name='drop_course'),
    path('student/my-courses/', views.StudentMyCourseListView.as_view(), name='my_courses'),
]
