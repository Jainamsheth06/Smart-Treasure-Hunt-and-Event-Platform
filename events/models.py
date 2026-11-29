import uuid
import io
import base64
import qrcode
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Event(models.Model):
    CATEGORY_CHOICES = [
        ('treasure_hunt', 'Treasure Hunt & Adventure'),
        ('tech', 'Hackathon & Tech Fest'),
        ('cultural', 'Cultural & Music'),
        ('sports', 'Sports & Fitness'),
        ('workshop', 'Workshop & Seminar'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='treasure_hunt')
    description = models.TextField()
    location_name = models.CharField(max_length=150, help_text="e.g., Central Campus Ground, Tech Park")
    venue_address = models.CharField(max_length=255)
    banner_url = models.CharField(max_length=300, default='https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1200&q=80')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_paid = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    capacity = models.PositiveIntegerField(default=100)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_events')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            self.slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

    def registered_count(self):
        return self.registrations.count()

    def remaining_seats(self):
        return max(0, self.capacity - self.registered_count())

    def is_sold_out(self):
        return self.remaining_seats() <= 0

    def __str__(self):
        return self.title


class EventRegistration(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('pending_payment', 'Pending Payment'),
        ('cancelled', 'Cancelled'),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='event_registrations')
    ticket_code = models.CharField(max_length=32, unique=True, blank=True)
    payment_status = models.CharField(max_length=20, default='confirmed')
    is_checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(blank=True, null=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'user')

    def save(self, *args, **kwargs):
        if not self.ticket_code:
            self.ticket_code = f"TKT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def get_qr_base64(self):
        qr = qrcode.QRCode(
            version=1,
            box_size=8,
            border=2,
        )
        data = f"TICKET:{self.ticket_code}|EVENT:{self.event.id}|USER:{self.user.username}"
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()

    def __str__(self):
        return f"{self.ticket_code} - {self.user.username} ({self.event.title})"
