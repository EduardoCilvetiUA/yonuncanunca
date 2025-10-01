from django.urls import path
from . import views

app_name = 'game'

urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.create_room, name='create_room'),
    path('join/', views.join_room, name='join_room'),
    path('room/<str:code>/', views.room_lobby, name='room_lobby'),
    path('game/<str:code>/', views.game_room, name='game_room'),
    path('results/<str:code>/', views.results, name='results'),
]