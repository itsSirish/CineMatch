from django.urls import path
from . import views

app_name = 'groups'

urlpatterns = [
    path('join/', views.join_group, name='join_group'),
    path('<int:group_id>/', views.group_lobby, name='group_lobby'),
]
