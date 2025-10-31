from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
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
    path('edit-stall/<int:stall_id>/', views.edit_stall, name='edit_stall'),
    path('delete-stall/<int:stall_id>/', views.delete_stall, name='delete_stall'),
    path("events-json/", views.event_data, name="events_json"),
    path("events/day/<str:date_str>/", views.day_view, name="day_view"),
    path('calendar/', views.calendar_view, name='calendar_view'), 
    path('upload_report/<int:event_id>/', views.upload_report, name='upload_report'),
    path('view-mou/<int:event_id>/', views.view_mou, name='view_mou'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
