from django.contrib import admin
# pyrefly: ignore [missing-import]
from .models import StudentProfile, Resource, Message

admin.site.register(StudentProfile)
admin.site.register(Resource)
admin.site.register(Message)