from django.core.exceptions import ObjectDoesNotExist
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, SMSVerification
from .serializers import (
    UserSignSerializer,
    UserProfileSerializer,
    SMSVerificationSerializer,
)
from .services.code_limited_service import is_code_limited, set_code_limited
from .services.validate_code import code_valid, delete_code_from_cache
from .tasks import issue_verification_code


class UserApiView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = UserSignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email'].lower().strip()

        if is_code_limited(email):
            return Response(
                {'error': 'Превышен лимит запросов кода. Попробуйте через минуту.'},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        issue_verification_code(email)
        set_code_limited(email)

        return Response(
            {'message': 'Код отправлен на указанный email.'},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=['get', 'patch'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        if request.method == 'GET':
            serializer = UserProfileSerializer(request.user, context={'request': request})
            return Response(serializer.data)

        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class SMSVerificationApiView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = SMSVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email'].lower().strip()
        code = serializer.validated_data['code'].strip()

        if not code_valid(email, code):
            return Response(
                {'error': 'Код недействителен или срок его действия истёк.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            verification = SMSVerification.objects.filter(
                email=email,
                code=code,
                is_used=False,
            ).latest('created_at')

            if not verification.is_code_valid():
                return Response(
                    {'error': 'Срок действия кода истёк.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            verification.is_used = True
            verification.save(update_fields=['is_used'])

            user, created = User.objects.get_or_create(
                email=email,
                defaults={'username': email.split('@')[0]},
            )

            delete_code_from_cache(email)
            refresh = RefreshToken.for_user(user)

            payload = {
                'message': 'Успешный вход! Хотите дополнить профиль?' if created else 'Успешный вход!',
                'is_new_user': created,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserProfileSerializer(user, context={'request': request}).data,
            }
            return Response(
                payload,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
            )

        except ObjectDoesNotExist:
            return Response(
                {'error': 'Код не найден или уже использован.'},
                status=status.HTTP_400_BAD_REQUEST,
            )