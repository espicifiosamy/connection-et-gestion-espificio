from django.urls import path, include
from rest_framework import routers
from . import views 
from .views import CategoryViewSet, WebConfigDetailView, ProductViewSet,\
      CurrentNewsletterPdfView, OrderEmailView, CustomTokenObtainPairView

from . import views 

router = routers.DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'config', WebConfigDetailView, basename='config')
router.register(r'produits', ProductViewSet, basename='product')

app_name = 'core'

urlpatterns = [
    path('home/', views.home, name='home'),
    path('auth/jwt/create', CustomTokenObtainPairView.as_view(), name='jwt-create'),
    path('newsletter/', CurrentNewsletterPdfView.as_view(), name='newsletter'),
    path('order/', OrderEmailView.as_view(), name='order')
] + router.urls
