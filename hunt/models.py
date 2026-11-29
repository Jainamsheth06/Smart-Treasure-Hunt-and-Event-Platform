import math
import uuid
import io
import base64
import qrcode
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from events.models import Event

def haversine_meters(lat1, lon1, lat2, lon2):
    """
    Computes real great-circle distance between two GPS coordinates in meters.
    """
    R = 6371000.0  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = (math.sin(dphi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) *
         math.sin(dlam / 2.0) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

class TreasureHunt(models.Model):
    HUNT_MODE_CHOICES = [
        ('sequential', 'Sequential (Unlock one by one)'),
        ('free_roam', 'Free Roam (Any order allowed)'),
    ]

    event = models.OneToOneField(Event, on_delete=models.CASCADE, related_name='hunt')
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    hunt_mode = models.CharField(max_length=20, choices=HUNT_MODE_CHOICES, default='sequential')
    created_at = models.DateTimeField(auto_now_add=True)

    def total_checkpoints(self):
        return self.checkpoints.count()

    def total_possible_score(self):
        return sum(c.points for c in self.checkpoints.all())

    def __str__(self):
        return f"Treasure Hunt: {self.title} ({self.event.title})"


class Checkpoint(models.Model):
    hunt = models.ForeignKey(TreasureHunt, on_delete=models.CASCADE, related_name='checkpoints')
    order_num = models.PositiveIntegerField(default=1, help_text="Order in sequential hunt")
    title = models.CharField(max_length=150)
    clue_text = models.TextField(help_text="Riddle or mystery clue directing to location")
    hint_text = models.TextField(blank=True, null=True, help_text="Optional hint if stuck")
    hint_penalty = models.IntegerField(default=10, help_text="Points deducted if hint used")
    
    # GPS Location
    latitude = models.DecimalField(max_digits=10, decimal_places=7, help_text="Target latitude")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, help_text="Target longitude")
    radius_meters = models.IntegerField(default=35, help_text="Allowed radius in meters for GPS geofence")
    
    # QR verification
    qr_token = models.CharField(max_length=64, unique=True, blank=True)
    points = models.IntegerField(default=100)

    class Meta:
        ordering = ['order_num']
        unique_together = ('hunt', 'order_num')

    def save(self, *args, **kwargs):
        if not self.qr_token:
            self.qr_token = f"HUNT-CHK-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def get_qr_base64(self):
        qr = qrcode.QRCode(
            version=1,
            box_size=8,
            border=2,
        )
        qr.add_data(self.qr_token)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#0F172A", back_color="#FFFFFF")
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()

    def __str__(self):
        return f"#{self.order_num}: {self.title} ({self.hunt.title})"


class HuntProgress(models.Model):
    hunt = models.ForeignKey(TreasureHunt, on_delete=models.CASCADE, related_name='progress_records')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hunt_progress')
    checkpoint = models.ForeignKey(Checkpoint, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(blank=True, null=True)
    hint_revealed = models.BooleanField(default=False)
    score_earned = models.IntegerField(default=0)
    submitted_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    submitted_lon = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    calculated_distance = models.FloatField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('hunt', 'user', 'checkpoint')

    def __str__(self):
        status = "Done" if self.is_completed else "Active"
        return f"{self.user.username} - {self.checkpoint.title} [{status}]"


class HuntScore(models.Model):
    hunt = models.ForeignKey(TreasureHunt, on_delete=models.CASCADE, related_name='leaderboard_scores')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hunt_scores')
    total_score = models.IntegerField(default=0)
    checkpoints_completed = models.PositiveIntegerField(default=0)
    last_completed_at = models.DateTimeField(blank=True, null=True)
    time_taken_seconds = models.IntegerField(default=0)

    class Meta:
        ordering = ['-total_score', 'last_completed_at']
        unique_together = ('hunt', 'user')

    def __str__(self):
        return f"{self.user.username} - {self.total_score} pts ({self.hunt.title})"
