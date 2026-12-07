from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register(r'user-sign', views.UserApiView, basename='user-sign')
router.register(r'user-verify', views.SMSVerificationApiView, basename='user-verify')

urlpatterns = router.urls