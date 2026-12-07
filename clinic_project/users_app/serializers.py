from rest_framework import serializers
from .models import User, SMSVerification


class UserSignSerializer(serializers.Serializer):
    email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'Необходимо указать email.',
            'invalid': 'Введите корректный email адрес.',
        },
    )


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'username',
            'role',
            'image',
            'is_active',
        ]
        read_only_fields = ['id', 'email', 'is_active']


class SMSVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField(
        required=True,
        error_messages={'required': 'Необходимо указать email.'},
    )
    code = serializers.CharField(
        max_length=4,
        min_length=4,
        required=True,
        error_messages={'required': 'Необходимо ввести код подтверждения.'},
    )