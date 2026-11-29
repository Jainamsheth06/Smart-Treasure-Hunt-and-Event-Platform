from django.contrib import admin
from .models import TreasureHunt, Checkpoint, HuntProgress, HuntScore

@admin.register(TreasureHunt)
class TreasureHuntAdmin(admin.ModelAdmin):
    list_display = ('title', 'event', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'story_line')

@admin.register(Checkpoint)
class CheckpointAdmin(admin.ModelAdmin):
    list_display = ('order_num', 'hunt', 'title', 'latitude', 'longitude', 'radius_meters', 'points', 'qr_token')
    list_filter = ('hunt',)
    search_fields = ('title', 'riddle', 'qr_token')

@admin.register(HuntProgress)
class HuntProgressAdmin(admin.ModelAdmin):
    list_display = ('hunt', 'user', 'checkpoint', 'is_completed', 'score_earned', 'completed_at')
    list_filter = ('is_completed', 'hunt')
    search_fields = ('user__username', 'checkpoint__title')

@admin.register(HuntScore)
class HuntScoreAdmin(admin.ModelAdmin):
    list_display = ('hunt', 'user', 'total_score', 'checkpoints_completed', 'last_completed_at')
    list_filter = ('hunt',)
    search_fields = ('user__username',)
