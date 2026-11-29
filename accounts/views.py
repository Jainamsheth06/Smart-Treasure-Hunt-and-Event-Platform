import random
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import UserRegisterForm, UserLoginForm, UserProfileEditForm
from events.models import EventRegistration
from events.email_service import send_welcome_email, send_verification_otp_email
from hunt.models import HuntProgress, HuntScore

def register_view(request):
    if request.user.is_authenticated:
        return redirect('events:catalog')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            profile = user.profile
            chosen_role = form.cleaned_data.get('role', 'participant')
            profile.role = chosen_role
            profile.team_name = form.cleaned_data.get('team_name', '')
            
            # Generate 6-digit numeric OTP code
            otp = f"{random.randint(100000, 999999)}"
            profile.verification_otp = otp
            profile.otp_created_at = timezone.now()
            profile.email_verified = False
            profile.save()
            
            if chosen_role == 'admin':
                user.is_staff = True
                user.is_superuser = True
                user.save()

            # Dispatch verification OTP to verified mail server
            sent_ok = send_verification_otp_email(user, otp)
            if sent_ok:
                messages.success(
                    request,
                    f"Email sent successfully to {user.email}! Please enter the 6-digit verification code below to activate your account."
                )
            else:
                messages.warning(
                    request,
                    f"Account created, but we could not deliver email to {user.email}. You can request a resend below."
                )

            # Store user id in session for verification page
            request.session['verify_user_id'] = user.id
            return redirect('accounts:verify_email')
    else:
        form = UserRegisterForm()
    return render(request, 'accounts/register.html', {'form': form})

def verify_email_view(request):
    user_id = request.session.get('verify_user_id')
    user = None
    if user_id:
        user = User.objects.filter(id=user_id).first()
    elif request.user.is_authenticated:
        user = request.user

    if not user:
        messages.info(request, "Please sign in or register to verify your account.")
        return redirect('accounts:login')

    profile = user.profile
    if profile.email_verified:
        messages.info(request, "Your email is already verified.")
        return redirect('events:catalog')

    if request.method == 'POST':
        entered_code = request.POST.get('otp_code', '').strip()
        
        if not entered_code:
            messages.error(request, "Please enter the 6-digit verification code.")
        elif not profile.verification_otp:
            messages.error(request, "No active verification code found. Please click 'Resend Code'.")
        elif entered_code != profile.verification_otp:
            messages.error(request, "Invalid verification code. Please check your inbox and try again.")
        else:
            # Check 10-minute expiry
            now = timezone.now()
            if profile.otp_created_at and (now - profile.otp_created_at).total_seconds() > 600:
                messages.error(request, "Verification code has expired (10-minute limit). Please request a new code.")
            else:
                # Mark as verified
                profile.email_verified = True
                profile.verification_otp = None
                profile.save()

                # Log user in
                login(request, user)
                request.session.pop('verify_user_id', None)

                # Send welcome email now that address is verified
                try:
                    send_welcome_email(user)
                except Exception:
                    pass

                messages.success(request, f"Email verified successfully! Welcome aboard, {user.username}.")
                return redirect('events:catalog')

    # Calculate remaining seconds for 10-min countdown
    remaining_seconds = 600
    if profile.otp_created_at:
        elapsed = (timezone.now() - profile.otp_created_at).total_seconds()
        remaining_seconds = max(0, int(600 - elapsed))

    return render(request, 'accounts/verify_email.html', {
        'target_user': user,
        'remaining_seconds': remaining_seconds,
    })

def resend_otp_view(request):
    user_id = request.session.get('verify_user_id')
    user = None
    if user_id:
        user = User.objects.filter(id=user_id).first()
    elif request.user.is_authenticated:
        user = request.user

    if not user:
        messages.error(request, "Session timed out. Please sign in.")
        return redirect('accounts:login')

    profile = user.profile
    now = timezone.now()

    # Rate limiting: 30-second cooldown
    if profile.otp_created_at and (now - profile.otp_created_at).total_seconds() < 30:
        messages.warning(request, "Please wait 30 seconds before requesting another code.")
        return redirect('accounts:verify_email')

    otp = f"{random.randint(100000, 999999)}"
    profile.verification_otp = otp
    profile.otp_created_at = now
    profile.save()

    sent_ok = send_verification_otp_email(user, otp)
    if sent_ok:
        messages.success(request, f"Email sent successfully to {user.email}! A fresh 6-digit verification code has been dispatched.")
    else:
        messages.error(request, f"Unable to deliver email to {user.email}. Please verify your email host is reachable.")

    return redirect('accounts:verify_email')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('events:catalog')
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            u = form.cleaned_data['username']
            p = form.cleaned_data['password']
            user = authenticate(request, username=u, password=p)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                next_url = request.GET.get('next')
                return redirect(next_url if next_url else 'events:catalog')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('events:catalog')

@login_required
def dashboard_view(request):
    role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if role == 'admin' or request.user.is_superuser:
        return redirect('events:admin_portal')
    elif role == 'organizer':
        return redirect('events:manage_events')

    registrations = EventRegistration.objects.filter(user=request.user).select_related('event')
    scores = HuntScore.objects.filter(user=request.user).select_related('hunt')
    recent_progress = HuntProgress.objects.filter(user=request.user).order_by('-completed_at')[:10]
    return render(request, 'accounts/dashboard.html', {
        'registrations': registrations,
        'scores': scores,
        'recent_progress': recent_progress,
    })

@login_required
def profile_view(request):
    user = request.user
    profile = user.profile
    role = profile.role

    if request.method == 'POST':
        form = UserProfileEditForm(request.POST, instance=profile)
        if form.is_valid():
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.email = form.cleaned_data.get('email', user.email)
            user.save()
            form.save()
            messages.success(request, "Your profile details have been updated successfully!")
            return redirect('accounts:profile')
    else:
        initial = {
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
        }
        form = UserProfileEditForm(instance=profile, initial=initial)

    context = {
        'form': form,
        'role': role,
    }

    if role == 'participant':
        context['registrations'] = EventRegistration.objects.filter(user=user).select_related('event')
        context['scores'] = HuntScore.objects.filter(user=user).select_related('hunt')
        context['total_checkpoints'] = HuntProgress.objects.filter(user=user, is_completed=True).count()
    elif role == 'organizer':
        from events.models import Event
        hosted_events = Event.objects.filter(created_by=user).order_by('-created_at')
        context['hosted_events'] = hosted_events
        context['total_hosted'] = hosted_events.count()
        context['total_attendees'] = EventRegistration.objects.filter(event__in=hosted_events).count()
    elif role == 'admin' or user.is_superuser:
        from events.models import Event
        from django.contrib.auth.models import User as UserModel
        context['total_users'] = UserModel.objects.count()
        context['total_events'] = Event.objects.count()
        context['total_registrations'] = EventRegistration.objects.count()

    return render(request, 'accounts/profile.html', context)

