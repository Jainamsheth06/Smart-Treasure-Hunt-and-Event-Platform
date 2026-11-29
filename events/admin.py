from django.contrib import admin
from .models import Event, EventRegistration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_paid', 'price', 'capacity', 'created_by', 'start_time', 'is_active')
    list_filter = ('category', 'is_paid', 'is_active', 'start_time')
    search_fields = ('title', 'description', 'location_name', 'venue_address')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_active',)

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('ticket_code', 'event', 'user', 'payment_status', 'is_checked_in', 'checked_in_at', 'registered_at')
    list_filter = ('payment_status', 'is_checked_in', 'event')
    search_fields = ('ticket_code', 'user__username', 'user__email', 'event__title')
    readonly_fields = ('ticket_code', 'registered_at')
