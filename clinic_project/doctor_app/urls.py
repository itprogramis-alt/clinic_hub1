from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('doctors', views.DoctorViewSet, basename='doctor')
router.register('doctor-schedules', views.ScheduleDoctorViewSet, basename='doctor-schedule')
router.register('reviews', views.ReviewDoctorViewSet, basename='review')
router.register('specializations', views.SpecializationViewSet, basename='specialization')

urlpatterns = [
    path('', include(router.urls)),
]