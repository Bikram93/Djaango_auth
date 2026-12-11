from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    
    # Static asset fallback handlers for direct and relative frontend requests
    re_path(r'^(?:.+/)?css/(?P<path>.*)$', serve, {'document_root': settings.BASE_DIR / 'frontend' / 'css'}),
    re_path(r'^(?:.+/)?js/(?P<path>.*)$', serve, {'document_root': settings.BASE_DIR / 'frontend' / 'js'}),
]
