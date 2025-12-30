from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView
from .models import Course, Enrollment

class TeacherRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'TEACHER'

class StudentRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'STUDENT'

class TeacherCourseListView(TeacherRequiredMixin, ListView):
    model = Course
    template_name = 'courses/teacher_courses.html'
    context_object_name = 'courses'

    def get_queryset(self):
        return Course.objects.filter(teacher=self.request.user)

class CourseStudentListView(TeacherRequiredMixin, DetailView):
    model = Course
    template_name = 'courses/course_students.html'
    context_object_name = 'course'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['enrollments'] = self.object.enrollments.filter(status=Enrollment.ENROLLED)
        return context

    def get_queryset(self):
        return Course.objects.filter(teacher=self.request.user)

class StudentCourseListView(StudentRequiredMixin, ListView):
    model = Course
    template_name = 'courses/student_available_courses.html'
    context_object_name = 'courses'

    def get_queryset(self):
        # Courses student is NOT enrolled in or has dropped
        enrolled_ids = Enrollment.objects.filter(
            student=self.request.user, 
            status=Enrollment.ENROLLED
        ).values_list('course_id', flat=True)
        return Course.objects.exclude(id__in=enrolled_ids)

class StudentMyCourseListView(StudentRequiredMixin, ListView):
    model = Enrollment
    template_name = 'courses/student_my_courses.html'
    context_object_name = 'enrollments'

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user, status=Enrollment.ENROLLED)

@login_required
def enroll_course(request, course_id):
    if not request.user.is_authenticated or request.user.role != 'STUDENT':
        return redirect('accounts:login')
    
    course = get_object_or_404(Course, id=course_id)
    enrollment, created = Enrollment.objects.get_or_create(
        course=course,
        student=request.user,
        defaults={'status': Enrollment.ENROLLED}
    )
    if not created:
        enrollment.status = Enrollment.ENROLLED
        enrollment.save()
    
    return redirect('courses:my_courses')

def drop_course(request, enrollment_id):
    if not request.user.is_authenticated or request.user.role != 'STUDENT':
        return redirect('accounts:login')
    
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, student=request.user)
    enrollment.status = Enrollment.DROPPED
    enrollment.save()
    return redirect('courses:my_courses')
