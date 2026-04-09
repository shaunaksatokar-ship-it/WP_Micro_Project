"""
FocusGrid Pro - Root URL Configuration
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from tracker import views as tracker_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', tracker_views.landing, name='landing'),
    path('accounts/', include('accounts.urls')),
    path('tracker/', include('tracker.urls')),
    path('dashboard/', include('dashboard.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
