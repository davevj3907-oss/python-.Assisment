"""
URL configuration for miniproject project.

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
from django.urls import path
from myapp import views  # replace "myapp" with the exact app folder that has views.py

urlpatterns = [
    path('', views.restaurant_list, name='restaurant_list'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('restaurant/<int:restaurant_id>/', views.menu_list, name='menu_list'),
    path('restaurant/<int:restaurant_id>/order/', views.place_order, name='place_order'),
    path('profile/', views.profile, name='profile'),
    path('base/', views.base, name='base'),
]