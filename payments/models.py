from django.db import models
from django.contrib.auth.models import User
from events.models import Event

class PaymentTransaction(models.Model):
    STATUS_CHOICES = [
        ('initiated', 'Initiated'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    GATEWAY_CHOICES = [
        ('mock', 'Instant Demo Gateway (Simulator)'),
        ('stripe', 'Stripe Pay'),
        ('razorpay', 'Razorpay UPI & Cards'),
        ('paypal', 'PayPal Express'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='payments')
    transaction_id = models.CharField(max_length=64, unique=True)
    provider = models.CharField(max_length=20, choices=GATEWAY_CHOICES, default='mock')
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initiated')
    gateway_response = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.transaction_id} - ${self.amount} ({self.status})"
