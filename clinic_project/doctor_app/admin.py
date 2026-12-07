from django.contrib import admin
from .models import Specialization, Doctor, ScheduleDoctor, ReviewDoctor


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'specialization')


@admin.register(ScheduleDoctor)
class ScheduleDoctorAdmin(admin.ModelAdmin):
    list_display = ('id', 'doctor', 'weekday')


@admin.register(ReviewDoctor)
class ReviewDoctorAdmin(admin.ModelAdmin):
    list_display = ('id', 'doctor', 'user')