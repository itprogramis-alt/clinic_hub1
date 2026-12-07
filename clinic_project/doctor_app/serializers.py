from rest_framework import serializers
from doctors_app.models import Doctor, ScheduleDoctor, ReviewDoctor, Specialization


class SpecializationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialization
        fields = '__all__'


class DoctorSerializer(serializers.ModelSerializer):
    specialization = SpecializationSerializer(read_only=True)
    specialization_id = serializers.PrimaryKeyRelatedField(
        queryset=Specialization.objects.all(),
        source='specialization',
        write_only=True,
    )
    rating = serializers.DecimalField(max_digits=3, decimal_places=1, read_only=True)

    class Meta:
        model = Doctor
        fields = '__all__'


class ScheduleDoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleDoctor
        fields = '__all__'


class ReviewDoctorSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = ReviewDoctor
        fields = '__all__'
        read_only_fields = ('user', 'moderation_status')