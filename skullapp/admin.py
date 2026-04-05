from django.contrib import admin

# Register your models here.

from .models import *
admin.site.register(ClassRoom)
admin.site.register(Student)
admin.site.register(Subject)
admin.site.register(Result)
admin.site.register(Term)
admin.site.register(Fee)



