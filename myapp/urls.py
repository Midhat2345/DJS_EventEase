from django.urls import path
from . import views

urlpatterns= [
    path('', views.home, name='home'),
    path('index/', views.index, name='index'),
    path('book-event/', views.book_event, name='book_event'),
    path('logout/', views.logout_view, name='logout'),
]