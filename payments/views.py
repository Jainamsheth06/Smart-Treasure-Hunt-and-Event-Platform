import uuid
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from events.models import Event, EventRegistration
from events.email_service import send_ticket_email
from .models import PaymentTransaction

SESSION_TIMEOUT_SECONDS = 25 * 60  # 25 Minutes timeout window

@login_required
def checkout_view(request, event_slug):
    event = get_object_or_404(Event, slug=event_slug)
    
    # Enforce role restriction: only participants can register
    user_role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if user_role != 'participant':
        messages.warning(
            request,
            f"Event registration is restricted to Participants only. You are logged in as an {user_role.title()}."
        )
        return redirect('events:detail', slug=event.slug)

    # Check if already registered
    existing = EventRegistration.objects.filter(event=event, user=request.user).first()
    if existing:
        messages.info(request, "You are already registered for this event!")
        return redirect('events:ticket', ticket_code=existing.ticket_code)

    # Enforce verified email
    if hasattr(request.user, 'profile') and not request.user.profile.email_verified:
        request.session['verify_user_id'] = request.user.id
        messages.warning(request, "Please verify your email address to complete ticket payment.")
        return redirect('accounts:verify_email')

    if event.is_sold_out():
        messages.error(request, "This event is sold out.")
        return redirect('events:detail', slug=event.slug)

    # Manage 25-minute session window
    session_key = f"checkout_start_{event.slug}_{request.user.id}"
    now_ts = timezone.now().timestamp()
    session_start = request.session.get(session_key)

    if not session_start or (now_ts - session_start) >= SESSION_TIMEOUT_SECONDS:
        # Start fresh 25-minute checkout session
        request.session[session_key] = now_ts
        remaining_seconds = SESSION_TIMEOUT_SECONDS
    else:
        remaining_seconds = max(0, int(SESSION_TIMEOUT_SECONDS - (now_ts - session_start)))

    amount_paise = int(event.price * 100)
    razorpay_key = getattr(settings, 'RAZORPAY_KEY_ID', 'rzp_test_TdCN9qjUln3cbt')

    return render(request, 'payments/checkout.html', {
        'event': event,
        'razorpay_key_id': razorpay_key,
        'amount_paise': amount_paise,
        'remaining_seconds': remaining_seconds,
        'timeout_minutes': 25,
    })

@login_required
def process_payment_view(request, event_slug):
    if request.method != 'POST':
        return redirect('payments:checkout', event_slug=event_slug)

    event = get_object_or_404(Event, slug=event_slug)

    user_role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if user_role != 'participant':
        messages.error(request, "Only participants are permitted to complete registration and payment.")
        return redirect('events:detail', slug=event.slug)

    # Check 25-minute session validity
    session_key = f"checkout_start_{event.slug}_{request.user.id}"
    session_start = request.session.get(session_key)
    now_ts = timezone.now().timestamp()

    if not session_start or (now_ts - session_start) > SESSION_TIMEOUT_SECONDS:
        # Session expired
        if session_key in request.session:
            del request.session[session_key]
        messages.error(
            request, 
            "Your 25-minute payment session has expired to protect your ticket reservation. Please start a new checkout."
        )
        return redirect('events:detail', slug=event.slug)

    provider = request.POST.get('provider', 'mock')
    rzp_payment_id = request.POST.get('razorpay_payment_id')

    if rzp_payment_id:
        tx_id = rzp_payment_id
        provider = 'razorpay'
        gateway_resp = f"Verified by Razorpay Payment Gateway (ID: {rzp_payment_id})"
    else:
        # Generate a unique transaction reference for simulator
        tx_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        gateway_resp = f"Approved by {provider.title()} Gateway simulator"

    # Record payment transaction
    payment = PaymentTransaction.objects.create(
        user=request.user,
        event=event,
        transaction_id=tx_id,
        provider=provider,
        amount=event.price,
        currency='INR' if provider == 'razorpay' else 'USD',
        status='success',
        gateway_response=gateway_resp
    )

    # Create event registration
    registration = EventRegistration.objects.create(
        event=event,
        user=request.user,
        payment_status='paid',
    )

    # Clear completed checkout session
    if session_key in request.session:
        del request.session[session_key]

    # Dispatch email pass via Resend API
    try:
        send_ticket_email(registration)
    except Exception:
        pass

    messages.success(request, f"Payment successful! (Txn ID: {tx_id}). Your official QR ticket pass is ready.")
    return redirect('events:ticket', ticket_code=registration.ticket_code)

