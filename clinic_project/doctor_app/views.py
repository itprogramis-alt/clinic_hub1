from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError

from doctors_app.models import Doctor, ScheduleDoctor, ReviewDoctor, Specialization
from doctors_app.serializers import (
    DoctorSerializer,
    ScheduleDoctorSerializer,
    ReviewDoctorSerializer,
    SpecializationSerializer,
)


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all().select_related('specialization').prefetch_related('clinics')
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=['get'])
    def schedules(self, request, pk=None):
        doctor = self.get_object()
        schedules = doctor.doctor_schedules.select_related('weekday').all()
        serializer = ScheduleDoctorSerializer(schedules, many=True)
        return Response(serializer.data)


class ScheduleDoctorViewSet(viewsets.ModelViewSet):
    queryset = ScheduleDoctor.objects.all().select_related('doctor', 'weekday')
    serializer_class = ScheduleDoctorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class ReviewDoctorViewSet(viewsets.ModelViewSet):
    queryset = ReviewDoctor.objects.all().select_related('user', 'doctor')
    serializer_class = ReviewDoctorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        user = self.request.user
        doctor = serializer.validated_data['doctor']

        existing = ReviewDoctor.objects.filter(user=user, doctor=doctor).first()
        if existing and existing.moderation_status != 'rejected':
            raise PermissionDenied("Вы уже оставили отзыв этому врачу.")

        if hasattr(user, 'appointments'):
            has_completed = user.appointments.filter(doctor=doctor, status='completed').exists()
            if not has_completed:
                raise PermissionDenied("Вы можете оставить отзыв только после завершённого приёма у этого врача.")

        if existing and existing.moderation_status == 'rejected':
            existing.rating = serializer.validated_data['rating']
            existing.text = serializer.validated_data['text']
            existing.moderation_status = 'pending'
            existing.save()
            serializer.instance = existing
            return

        serializer.save(user=user)


class SpecializationViewSet(viewsets.ModelViewSet):
    queryset = Specialization.objects.all()
    serializer_class = SpecializationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]