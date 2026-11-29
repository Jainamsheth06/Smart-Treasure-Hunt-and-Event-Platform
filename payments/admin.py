from django.contrib import admin
from .models import PaymentTransaction

@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'user', 'event', 'amount', 'currency', 'provider', 'status', 'created_at')
    list_filter = ('status', 'provider', 'currency')
    search_fields = ('transaction_id', 'user__username', 'event__title')
    readonly_fields = ('created_at',)
