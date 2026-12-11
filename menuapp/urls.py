from django.urls import path
from .views import (
    MenuListView,
    MenuCreateView,
    MenuUpdateView,
    MenuDeleteView
)

urlpatterns = [
    path('', MenuListView.as_view(), name='menu_list'),
    path('add/', MenuCreateView.as_view(), name='menu_add'),
    path('<int:pk>/edit/', MenuUpdateView.as_view(), name='menu_edit'),
    path('<int:pk>/delete/', MenuDeleteView.as_view(), name='menu_delete'),
]