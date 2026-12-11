from django.shortcuts import render

from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import MenuItem


class MenuListView(ListView):
    model = MenuItem
    template_name = 'menu/menu_list.html'
    context_object_name = 'items'


class MenuCreateView(LoginRequiredMixin, CreateView):
    model = MenuItem
    fields = ['name', 'price', 'category', 'available', 'restaurant']
    template_name = 'menu/menu_form.html'
    success_url = reverse_lazy('menu_list')


class MenuUpdateView(LoginRequiredMixin, UpdateView):
    model = MenuItem
    fields = ['name', 'price', 'category', 'available', 'restaurant']
    template_name = 'menu/menu_form.html'
    success_url = reverse_lazy('menu_list')


class MenuDeleteView(LoginRequiredMixin, DeleteView):
    model = MenuItem
    template_name = 'menu/menu_confirm_delete.html'
    success_url = reverse_lazy('menu_list')

# Create your views here.
