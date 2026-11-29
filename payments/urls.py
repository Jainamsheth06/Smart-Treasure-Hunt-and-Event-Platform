from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('checkout/<slug:event_slug>/', views.checkout_view, name='checkout'),
    path('process/<slug:event_slug>/', views.process_payment_view, name='process_payment'),
]
