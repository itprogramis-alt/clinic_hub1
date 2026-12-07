"""
URL configuration for clinic_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
clinic_project     users.py from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers

from clinic_app.urls import router as clinic_router
from users_app.urls import router as users_router
from doctors_app.urls import router as doctors_router
from .views import (
    home_view,
    categories_view,
    clinics_view,
    doctors_view,
    clinic_detail_view,
    services_and_specializations_view,
    doctor_detail_view,
    auth_view,
    profile_view,
)

api_router = routers.DefaultRouter()
api_router.registry.extend(clinic_router.registry)
api_router.registry.extend(users_router.registry)
api_router.registry.extend(doctors_router.registry)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('categories/', categories_view, name='categories'),
    path('clinics/', clinics_view, name='clinics'),
    path('doctors/', doctors_view, name='doctors'),
    path('clinics/<int:pk>/', clinic_detail_view, name='clinic_detail'),
    path('doctors/<int:pk>/', doctor_detail_view, name='doctor_detail'),
    path('catalog/', services_and_specializations_view, name='catalog'),
    path('login/', auth_view, name='login'),
    path('profile/', profile_view, name='profile'),
    path('api/', include(api_router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)