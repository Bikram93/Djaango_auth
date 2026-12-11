from django.urls import path
from . import views

urlpatterns = [
    # Static View Page Triggers & Common URL Aliases
    path('', views.login_page, name='login_page'),
    path('login/', views.login_page, name='login_page_alt'),
    path('login.html', views.login_page, name='login_html'),
    path('register/', views.register_page, name='register_page'),
    path('register.html', views.register_page, name='register_html'),
    path('dashboard/', views.dashboard_page, name='dashboard_page'),
    path('dashboard.html', views.dashboard_page, name='dashboard_html'),

    # Background System API Core Interfaces
    path('api/register/', views.register_api, name='register_api'),
    path('api/login/', views.login_api, name='login_api'),
    path('api/logout/', views.logout_api, name='logout_api'),
    path('api/dashboard/customer/', views.customer_dashboard_api, name='customer_dashboard_api'),
    path('api/dashboard/seller/', views.seller_dashboard_api, name='seller_dashboard_api'),

    # Direct Endpoint Aliases for decoupled frontend fetch calls
    path('logout/', views.logout_api, name='logout_api_direct'),
    path('dashboard/customer/', views.customer_dashboard_api, name='customer_dashboard_api_direct'),
    path('dashboard/seller/', views.seller_dashboard_api, name='seller_dashboard_api_direct'),

    # User Activation Trigger
    path('activate/<int:uidb64>/<str:token>/', views.activate_api, name='activate_api'),
]
