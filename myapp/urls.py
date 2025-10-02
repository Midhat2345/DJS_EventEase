from django.urls import path
from . import views

urlpatterns= [
    path('', views.home, name='home'),
    path('index/', views.index, name='index'),
    path('book-event/', views.book_event, name='book_event'),
    path('delete/<int:event_id>/', views.delete_event, name='delete_event'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit-event/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),

]