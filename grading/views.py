from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import UpdateView, ListView
from django.urls import reverse
from django import forms
from .models import GradePolicy, GradeRecord
from courses.models import Course, Enrollment

class TeacherRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'TEACHER'

class GradePolicyForm(forms.ModelForm):
    class Meta:
        model = GradePolicy
        fields = ['weight_usual', 'weight_midterm', 'weight_final']
        widgets = {
            'weight_usual': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'weight_midterm': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'weight_final': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
        }

class GradePolicyUpdateView(TeacherRequiredMixin, UpdateView):
    model = GradePolicy
    form_class = GradePolicyForm
    template_name = 'grading/policy_form.html'

    def get_object(self, queryset=None):
        course_id = self.kwargs.get('course_id')
        course = get_object_or_404(Course, id=course_id, teacher=self.request.user)
        policy, created = GradePolicy.objects.get_or_create(course=course)
        return policy

    def get_success_url(self):
        return reverse('courses:teacher_courses')

    def form_valid(self, form):
        # Validation is already in model.clean, but let's be safe
        if sum([form.cleaned_data['weight_usual'], form.cleaned_data['weight_midterm'], form.cleaned_data['weight_final']]) != 100:
            form.add_error(None, "Total weights must equal 100.")
            return self.form_invalid(form)
        return super().form_valid(form)

class GradeEntryListView(TeacherRequiredMixin, ListView):
    template_name = 'grading/grade_entry.html'
    context_object_name = 'enrollments'

    def get_queryset(self):
        self.course = get_object_or_404(Course, id=self.kwargs.get('course_id'), teacher=self.request.user)
        return Enrollment.objects.filter(course=self.course, status=Enrollment.ENROLLED)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.course
        # Ensure GradeRecord exists for each enrollment
        for enrollment in context['enrollments']:
            GradeRecord.objects.get_or_create(enrollment=enrollment)
        return context

# View for individual grade updates
def update_grade(request, enrollment_id):
    if not request.user.is_authenticated or request.user.role != 'TEACHER':
        return redirect('accounts:login')
    
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, course__teacher=request.user)
    record, _ = GradeRecord.objects.get_or_create(enrollment=enrollment)
    
    if request.method == 'POST':
        record.usual_score = request.POST.get('usual') or None
        record.midterm_score = request.POST.get('midterm') or None
        record.final_score = request.POST.get('final') or None
        record.save()
        return redirect('grading:grade_entry', course_id=enrollment.course.id)
    
    return redirect('grading:grade_entry', course_id=enrollment.course.id)

class StudentRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'STUDENT'

class StudentGradesListView(StudentRequiredMixin, ListView):
    model = GradeRecord
    template_name = 'grading/student_grades.html'
    context_object_name = 'grade_records'

    def get_queryset(self):
        return GradeRecord.objects.filter(
            enrollment__student=self.request.user,
            enrollment__status=Enrollment.ENROLLED
        )
