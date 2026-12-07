from rest_framework import viewsets
from .models import Category, Clinic, Schedule, Service
from .serializers import (
    CategorySerializer,
    ClinicSerializer,
    ScheduleSerializer,
    ServiceSerializer,
)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer


class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializer


class ClinicViewSet(viewsets.ModelViewSet):
    queryset = Clinic.objects.all().select_related('category', 'schedule').prefetch_related('services')
    serializer_class = ClinicSerializer