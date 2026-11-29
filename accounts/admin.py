from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'team_name', 'phone', 'total_hunt_points')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email', 'team_name', 'phone')
