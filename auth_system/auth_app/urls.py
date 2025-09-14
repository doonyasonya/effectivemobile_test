from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('user/', views.user_update_or_delete, name='user_update_or_delete'),
    path('rules/', views.rules, name='rules_list'),
    path('rules/<int:pk>/', views.rules, name='rules_detail'),
    path('products/', views.products, name='products_list'),
    path('products/<int:pk>/', views.products, name='products_detail'),
    path('orders/', views.orders, name='orders_list'),
    path('orders/<int:pk>/', views.orders, name='orders_detail'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
