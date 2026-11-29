from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.db.models import Q, Sum, Count
from .models import Event, EventRegistration
from .forms import EventForm
from .email_service import send_ticket_email

def is_organizer_or_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_staff or user.is_superuser:
        return True
    return getattr(getattr(user, 'profile', None), 'role', '') in ['organizer', 'admin']

def is_admin_or_superuser(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    return getattr(getattr(user, 'profile', None), 'role', '') == 'admin'

def catalog_view(request):
    category = request.GET.get('category')
    search = request.GET.get('search')
    
    events = Event.objects.filter(is_active=True).order_by('start_time')
    if category:
        events = events.filter(category=category)
    if search:
        events = events.filter(Q(title__icontains=search) | Q(description__icontains=search) | Q(location_name__icontains=search))
    
    # Check if user is registered for any
    user_reg_event_ids = set()
    if request.user.is_authenticated:
        user_reg_event_ids = set(EventRegistration.objects.filter(user=request.user).values_list('event_id', flat=True))

    categories = Event.CATEGORY_CHOICES
    return render(request, 'events/catalog.html', {
        'events': events,
        'categories': categories,
        'selected_category': category,
        'search_query': search or '',
        'user_reg_event_ids': user_reg_event_ids,
    })

def detail_view(request, slug):
    event = get_object_or_404(Event, slug=slug)
    user_registration = None
    if request.user.is_authenticated:
        user_registration = EventRegistration.objects.filter(event=event, user=request.user).first()
    
    return render(request, 'events/detail.html', {
        'event': event,
        'registration': user_registration,
    })

@login_required
def register_event_view(request, slug):
    event = get_object_or_404(Event, slug=slug)
    
    # Enforce role restriction: only participants can register
    user_role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if user_role != 'participant':
        messages.warning(
            request,
            f"Registration is restricted to Participants only. You are currently logged in as an {user_role.title()}."
        )
        return redirect('events:detail', slug=event.slug)

    # Enforce email verification
    if hasattr(request.user, 'profile') and not request.user.profile.email_verified:
        request.session['verify_user_id'] = request.user.id
        messages.warning(request, "Please verify your email address before booking event passes.")
        return redirect('accounts:verify_email')

    # Check existing registration
    existing = EventRegistration.objects.filter(event=event, user=request.user).first()
    if existing:
        messages.info(request, "You are already registered for this event!")
        return redirect('events:ticket', ticket_code=existing.ticket_code)

    if event.is_sold_out():
        messages.error(request, "Sorry, this event is completely sold out!")
        return redirect('events:detail', slug=event.slug)

    # If it's a paid event, redirect to payment checkout
    if event.is_paid and event.price > 0:
        return redirect('payments:checkout', event_slug=event.slug)

    # Otherwise free registration
    registration = EventRegistration.objects.create(
        event=event,
        user=request.user,
        payment_status='confirmed',
    )
    # Trigger Resend email
    try:
        send_ticket_email(registration)
    except Exception:
        pass

    messages.success(request, f"Registration successful for {event.title}! Here is your entry pass.")
    return redirect('events:ticket', ticket_code=registration.ticket_code)

@login_required
def ticket_view(request, ticket_code):
    registration = get_object_or_404(EventRegistration, ticket_code=ticket_code)
    # Allow user or organizer/staff
    if registration.user != request.user and not request.user.is_staff:
        messages.error(request, "Unauthorized access to this ticket pass.")
        return redirect('events:catalog')
    
    qr_b64 = registration.get_qr_base64()
    return render(request, 'events/ticket.html', {
        'registration': registration,
        'event': registration.event,
        'qr_b64': qr_b64,
    })

@login_required
def checkin_scanner_view(request):
    """Organizer view for scanning ticket QR codes at the gate."""
    return render(request, 'events/checkin_scanner.html')

@login_required
def api_verify_ticket(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST method required.'}, status=405)
    
    code = request.POST.get('ticket_code', '').strip()
    if not code:
        return JsonResponse({'status': 'error', 'message': 'Ticket code is required.'}, status=400)

    # Could be raw code like "TKT-1234ABCD" or QR payload like "TICKET:TKT-1234ABCD|..."
    if "TICKET:" in code:
        parts = code.split('|')
        for p in parts:
            if p.startswith("TICKET:"):
                code = p.replace("TICKET:", "").strip()

    try:
        reg = EventRegistration.objects.select_related('user', 'event').get(ticket_code=code)
    except EventRegistration.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': f'Ticket "{code}" not found in database.'}, status=404)

    if reg.is_checked_in:
        return JsonResponse({
            'status': 'warning',
            'message': f'Already checked in at {reg.checked_in_at.strftime("%I:%M %p")}.',
            'attendee': reg.user.get_full_name() or reg.user.username,
            'event': reg.event.title,
            'ticket_code': reg.ticket_code,
        })

    reg.is_checked_in = True
    reg.checked_in_at = timezone.now()
    reg.save()

    return JsonResponse({
        'status': 'success',
        'message': f'Checked in successfully!',
        'attendee': reg.user.get_full_name() or reg.user.username,
        'event': reg.event.title,
        'ticket_code': reg.ticket_code,
    })

# ==========================================
# ORGANIZER & ADMIN / SUPERUSER MANAGEMENT
# ==========================================

@login_required
def create_event_view(request):
    """Event Organizers and Admins configure category, pricing, venue, and create events."""
    if not is_organizer_or_admin(request.user):
        messages.error(request, "Access denied. Only Event Organizers and Admins can create events.")
        return redirect('events:catalog')

    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            messages.success(request, f"Event '{event.title}' created successfully! Category: {event.get_category_display()}, Price: {'FREE' if not event.is_paid else '$' + str(event.price)}.")
            return redirect('events:manage_events')
    else:
        form = EventForm()

    return render(request, 'events/event_form.html', {
        'form': form,
        'action_title': 'Create New Event',
        'button_label': 'Publish Event',
        'is_admin': is_admin_or_superuser(request.user),
    })

@login_required
def edit_event_view(request, slug):
    """Organizers edit their own events; Admins can edit ANY event."""
    if not is_organizer_or_admin(request.user):
        messages.error(request, "Access denied.")
        return redirect('events:catalog')

    event = get_object_or_404(Event, slug=slug)
    is_admin = is_admin_or_superuser(request.user)

    # Permission check: event creator or admin
    if event.created_by != request.user and not is_admin:
        messages.error(request, "You can only edit events created by you.")
        return redirect('events:manage_events')

    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Event '{event.title}' updated successfully!")
            return redirect('events:manage_events')
    else:
        form = EventForm(instance=event)

    return render(request, 'events/event_form.html', {
        'form': form,
        'event': event,
        'action_title': f'Edit Event: {event.title}',
        'button_label': 'Save Changes',
        'is_admin': is_admin,
    })

@login_required
def delete_event_view(request, slug):
    """Delete an event (Organizer for own, Admin for any)."""
    if not is_organizer_or_admin(request.user):
        messages.error(request, "Access denied.")
        return redirect('events:catalog')

    event = get_object_or_404(Event, slug=slug)
    is_admin = is_admin_or_superuser(request.user)

    if event.created_by != request.user and not is_admin:
        messages.error(request, "You can only delete events created by you.")
        return redirect('events:manage_events')

    if request.method == 'POST':
        title = event.title
        event.delete()
        messages.success(request, f"Event '{title}' has been deleted.")
        return redirect('events:manage_events')

    return render(request, 'events/event_confirm_delete.html', {
        'event': event,
        'is_admin': is_admin,
    })

@login_required
def manage_events_view(request):
    """
    Organizer / Admin portal:
    - Organizers see and manage events they created.
    - Admins see and manage ALL events across all organizers with superuser stats.
    """
    if not is_organizer_or_admin(request.user):
        messages.error(request, "Access restricted to Event Organizers and Administrators.")
        return redirect('events:catalog')

    is_admin = is_admin_or_superuser(request.user)

    if is_admin:
        events = Event.objects.all().order_by('-created_at')
        portal_title = "Platform-Wide Event Control (Superuser / Admin)"
    else:
        events = Event.objects.filter(created_by=request.user).order_by('-created_at')
        portal_title = "Organizer Event Hub"

    # Compute quick stats
    total_events = events.count()
    active_events = events.filter(is_active=True).count()
    total_registrations = EventRegistration.objects.filter(event__in=events).count()

    return render(request, 'events/manage_events.html', {
        'events': events,
        'portal_title': portal_title,
        'is_admin': is_admin,
        'total_events': total_events,
        'active_events': active_events,
        'total_registrations': total_registrations,
    })

@login_required
def event_attendees_view(request, slug):
    """View registered participants for an event (Organizer or Admin)."""
    if not is_organizer_or_admin(request.user):
        messages.error(request, "Access denied.")
        return redirect('events:catalog')

    event = get_object_or_404(Event, slug=slug)
    is_admin = is_admin_or_superuser(request.user)

    if event.created_by != request.user and not is_admin:
        messages.error(request, "You do not have permission to view attendees for this event.")
        return redirect('events:manage_events')

    registrations = event.registrations.select_related('user', 'user__profile').order_by('-registered_at')
    checked_in_count = registrations.filter(is_checked_in=True).count()

    return render(request, 'events/event_attendees.html', {
        'event': event,
        'registrations': registrations,
        'checked_in_count': checked_in_count,
        'total_registered': registrations.count(),
        'is_admin': is_admin,
    })

@login_required
def admin_portal_view(request):
    """
    Superuser / Admin Central Control Room:
    Oversees all users, roles, events, registrations, revenue, and hunts.
    """
    if not is_admin_or_superuser(request.user):
        messages.error(request, "Access restricted to Platform Administrators and Superusers.")
        return redirect('events:catalog')

    from payments.models import PaymentTransaction
    from hunt.models import TreasureHunt, HuntScore
    from accounts.models import UserProfile

    # User metrics
    total_users = User.objects.count()
    role_counts = {
        'participant': UserProfile.objects.filter(role='participant').count(),
        'organizer': UserProfile.objects.filter(role='organizer').count(),
        'admin': UserProfile.objects.filter(role='admin').count(),
    }

    # Event metrics
    total_events = Event.objects.count()
    active_events = Event.objects.filter(is_active=True).count()
    total_registrations = EventRegistration.objects.count()
    checked_in_registrations = EventRegistration.objects.filter(is_checked_in=True).count()

    # Financial metrics
    total_revenue = PaymentTransaction.objects.filter(status='success').aggregate(total=Sum('amount'))['total'] or 0
    recent_transactions = PaymentTransaction.objects.select_related('user', 'event').order_by('-created_at')[:10]

    # Hunts
    total_hunts = TreasureHunt.objects.count()
    recent_scores = HuntScore.objects.select_related('user', 'hunt').order_by('-total_score')[:10]

    all_events = Event.objects.select_related('created_by').order_by('-created_at')[:15]

    return render(request, 'events/admin_portal.html', {
        'total_users': total_users,
        'role_counts': role_counts,
        'total_events': total_events,
        'active_events': active_events,
        'total_registrations': total_registrations,
        'checked_in_registrations': checked_in_registrations,
        'total_revenue': total_revenue,
        'recent_transactions': recent_transactions,
        'total_hunts': total_hunts,
        'recent_scores': recent_scores,
        'all_events': all_events,
    })

