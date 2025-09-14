from django.urls import path, include

urlpatterns = [
    # path('admin/', admin.site.urls),  # Disabled admin
    path('api/', include('auth_app.urls')),
]
