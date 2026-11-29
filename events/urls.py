from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    path('', views.catalog_view, name='catalog'),
    path('manage/', views.manage_events_view, name='manage_events'),
    path('create/', views.create_event_view, name='create_event'),
    path('event/<slug:slug>/', views.detail_view, name='detail'),
    path('event/<slug:slug>/edit/', views.edit_event_view, name='edit_event'),
    path('event/<slug:slug>/delete/', views.delete_event_view, name='delete_event'),
    path('event/<slug:slug>/attendees/', views.event_attendees_view, name='event_attendees'),
    path('event/<slug:slug>/register/', views.register_event_view, name='register'),
    path('ticket/<str:ticket_code>/', views.ticket_view, name='ticket'),
    path('checkin/', views.checkin_scanner_view, name='checkin_scanner'),
    path('api/verify-ticket/', views.api_verify_ticket, name='api_verify_ticket'),
    path('admin-portal/', views.admin_portal_view, name='admin_portal'),
]
