from django.db import models
from django.core.exceptions import ValidationError


class Subject(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class ClassRoom(models.Model):
    name = models.CharField(max_length=20)
    subjects = models.ManyToManyField(Subject, blank=True)

    def __str__(self):
        return self.name


class Student(models.Model):
    admission_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    parent_contact = models.CharField(max_length=15)
    classroom = models.ForeignKey(ClassRoom, on_delete=models.CASCADE)
    gender = models.CharField(max_length=10, choices=[
        ('Male', 'Male'),
        ('Female', 'Female')
    ])

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    # 🔥 Subjects now come from classroom (NO duplication)
    def get_subjects(self):
        return self.classroom.subjects.all()

    def total_marks(self):
        return sum(result.marks for result in self.result_set.all())

    def average_marks(self):
        results = self.result_set.all()
        return self.total_marks() / results.count() if results.exists() else 0

    def overall_grade(self):
        avg = self.average_marks()
        if avg >= 80:
            return "A"
        elif avg >= 70:
            return "B"
        elif avg >= 60:
            return "C"
        elif avg >= 50:
            return "D"
        else:
            return "E"


class Term(models.Model):
    name = models.CharField(max_length=20)
    year = models.IntegerField()

    def __str__(self):
        return f"{self.name} {self.year}"


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    marks = models.IntegerField()
    term = models.ForeignKey(Term, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('student', 'subject', 'term')

    def clean(self):
        # ✅ Marks validation
        if self.marks < 0 or self.marks > 100:
            raise ValidationError("Marks must be between 0 and 100")

        # ✅ Max 9 subjects per term
        existing = Result.objects.filter(
            student=self.student,
            term=self.term
        ).exclude(id=self.id)

        if existing.count() >= 9:
            raise ValidationError("A student cannot have more than 9 subjects per term.")

        # ✅ Ensure subject belongs to classroom
        if self.subject not in self.student.classroom.subjects.all():
            raise ValidationError("This subject is not assigned to the student's class.")

    def grade(self):
        if self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        elif self.marks >= 50:
            return "D"
        else:
            return "E"

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.marks}"


class Fee(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    term = models.ForeignKey(Term, on_delete=models.CASCADE)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_date = models.DateField(auto_now=True)

    class Meta:
        unique_together = ('student', 'term')

    def balance(self):
        return self.amount_due - self.amount_paid

    def is_paid(self):
        return self.balance() <= 0

    def __str__(self):
        return f"{self.student} - {self.term} - Balance: {self.balance()}"
    

class Transaction(models.Model):
    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=[('Success', 'Success'), ('Failed', 'Failed')])
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone_number} - {self.amount} - {self.status}"      