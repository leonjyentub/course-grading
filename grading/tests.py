from django.test import TestCase
from django.core.exceptions import ValidationError
from accounts.models import User
from courses.models import Course, Enrollment
from grading.models import GradePolicy, GradeRecord

class GradingSystemTest(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(username='teacher', password='password', role='TEACHER', display_name='Prof. Smith')
        self.student = User.objects.create_user(username='student', password='password', role='STUDENT', display_name='John Doe')
        self.course = Course.objects.create(code='CS101', name='Intro to CS', teacher=self.teacher)
        self.policy = GradePolicy.objects.create(
            course=self.course,
            weight_usual=30,
            weight_midterm=30,
            weight_final=40
        )
        self.enrollment = Enrollment.objects.create(course=self.course, student=self.student)

    def test_grade_calculation(self):
        record, _ = GradeRecord.objects.get_or_create(enrollment=self.enrollment)
        record.usual_score = 80
        record.midterm_score = 90
        record.final_score = 70
        record.save()
        
        # 80*0.3 + 90*0.3 + 70*0.4 = 24 + 27 + 28 = 79
        self.assertEqual(record.total_score, 79.0)

    def test_policy_validation(self):
        invalid_policy = GradePolicy(course=self.course, weight_usual=50, weight_midterm=50, weight_final=50)
        with self.assertRaises(ValidationError):
            invalid_policy.full_clean()
            invalid_policy.save()

    def test_enrollment_uniqueness(self):
        with self.assertRaises(Exception): # IntegrityError
            Enrollment.objects.create(course=self.course, student=self.student)
