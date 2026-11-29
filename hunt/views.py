from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from events.models import EventRegistration
from .models import TreasureHunt, Checkpoint, HuntProgress, HuntScore, haversine_meters

@login_required
def hunt_dashboard(request, hunt_id):
    hunt = get_object_or_404(TreasureHunt.objects.select_related('event'), id=hunt_id)
    
    # Enforce role restriction: only participants can play
    user_role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if user_role != 'participant':
        messages.warning(
            request, 
            f"Treasure Hunt challenges are exclusively open to Participants. You are logged in as an {user_role.title()}."
        )
        return redirect('events:detail', slug=hunt.event.slug)

    # Verify user registered for event
    registration = EventRegistration.objects.filter(event=hunt.event, user=request.user).first()
    if not registration:
        messages.warning(request, f"Please register for '{hunt.event.title}' before joining the treasure hunt.")
        return redirect('events:detail', slug=hunt.event.slug)

    # Get all checkpoints in order
    checkpoints = list(hunt.checkpoints.all().order_by('order_num'))
    total_count = len(checkpoints)

    # Get user progress records
    progress_map = {p.checkpoint_id: p for p in HuntProgress.objects.filter(hunt=hunt, user=request.user)}
    
    current_checkpoint = None
    completed_checkpoints = []
    
    for chk in checkpoints:
        prog = progress_map.get(chk.id)
        if prog and prog.is_completed:
            completed_checkpoints.append(chk)
        elif not current_checkpoint:
            current_checkpoint = chk
            # If no progress object yet, create unlocked record
            if not prog:
                progress_map[chk.id] = HuntProgress.objects.create(
                    hunt=hunt, user=request.user, checkpoint=chk
                )

    hunt_score, _ = HuntScore.objects.get_or_create(hunt=hunt, user=request.user)

    current_prog = progress_map.get(current_checkpoint.id) if current_checkpoint else None
    is_finished = (current_checkpoint is None and total_count > 0)

    # Current user's rank
    rank = HuntScore.objects.filter(hunt=hunt, total_score__gt=hunt_score.total_score).count() + 1

    return render(request, 'hunt/dashboard.html', {
        'hunt': hunt,
        'checkpoints': checkpoints,
        'current_checkpoint': current_checkpoint,
        'current_progress': current_prog,
        'completed_checkpoints': completed_checkpoints,
        'completed_count': len(completed_checkpoints),
        'total_count': total_count,
        'hunt_score': hunt_score,
        'is_finished': is_finished,
        'rank': rank,
        'locationiq_api_key': getattr(settings, 'LOCATIONIQ_API_KEY', 'pk.138ae64aded79c3c681836b26e49a39d'),
    })

@login_required
def verify_checkpoint_api(request, hunt_id):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required.'}, status=405)

    user_role = getattr(getattr(request.user, 'profile', None), 'role', 'participant')
    if user_role != 'participant':
        return JsonResponse({'status': 'error', 'message': 'Treasure hunt challenges are exclusively open to Participants.'}, status=403)

    hunt = get_object_or_404(TreasureHunt, id=hunt_id)
    checkpoint_id = request.POST.get('checkpoint_id')
    qr_token = request.POST.get('qr_token', '').strip()
    lat_str = request.POST.get('latitude')
    lon_str = request.POST.get('longitude')
    bypass_gps = request.POST.get('bypass_gps', 'false').lower() == 'true'

    checkpoint = get_object_or_404(Checkpoint, id=checkpoint_id, hunt=hunt)

    # Validate QR Token
    if qr_token != checkpoint.qr_token:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid QR Code token! Make sure you are scanning the physical marker for this clue.'
        }, status=400)

    # Validate GPS Coordinates
    distance_meters = 0.0
    if lat_str and lon_str:
        try:
            user_lat = float(lat_str)
            user_lon = float(lon_str)
            distance_meters = haversine_meters(
                user_lat, user_lon,
                float(checkpoint.latitude), float(checkpoint.longitude)
            )
            
            # If distance exceeds allowed radius and not in demo bypass mode
            if distance_meters > checkpoint.radius_meters and not bypass_gps:
                return JsonResponse({
                    'status': 'error',
                    'message': f'GPS Check Failed: You are {int(distance_meters)}m away! Checkpoint radius is {checkpoint.radius_meters}m. Walk closer to the target zone.',
                    'distance_meters': round(distance_meters, 1),
                    'allowed_radius': checkpoint.radius_meters
                }, status=400)
        except (ValueError, TypeError):
            if not bypass_gps:
                return JsonResponse({'status': 'error', 'message': 'Invalid GPS coordinate data.'}, status=400)
    elif not bypass_gps:
        return JsonResponse({'status': 'error', 'message': 'GPS location is required. Please grant location permissions.'}, status=400)

    # Check or create progress
    prog, _ = HuntProgress.objects.get_or_create(hunt=hunt, user=request.user, checkpoint=checkpoint)
    if prog.is_completed:
        return JsonResponse({'status': 'warning', 'message': 'This checkpoint is already cleared!'})

    # Calculate final points
    earned_points = checkpoint.points
    if prog.hint_revealed:
        earned_points = max(10, earned_points - checkpoint.hint_penalty)

    prog.is_completed = True
    prog.completed_at = timezone.now()
    prog.score_earned = earned_points
    if lat_str and lon_str:
        prog.submitted_lat = float(lat_str)
        prog.submitted_lon = float(lon_str)
    prog.calculated_distance = distance_meters
    prog.save()

    # Update total score
    hunt_score, _ = HuntScore.objects.get_or_create(hunt=hunt, user=request.user)
    hunt_score.total_score += earned_points
    hunt_score.checkpoints_completed += 1
    hunt_score.last_completed_at = timezone.now()
    hunt_score.save()

    # Check if there is a next checkpoint
    next_checkpoint = Checkpoint.objects.filter(hunt=hunt, order_num__gt=checkpoint.order_num).order_num().first() if hasattr(Checkpoint.objects, 'order_num') else Checkpoint.objects.filter(hunt=hunt, order_num__gt=checkpoint.order_num).order_by('order_num').first()

    return JsonResponse({
        'status': 'success',
        'message': f'Checkpoint verified successfully! +{earned_points} points awarded.',
        'earned_points': earned_points,
        'total_score': hunt_score.total_score,
        'has_next': next_checkpoint is not None,
        'next_order': next_checkpoint.order_num if next_checkpoint else None
    })

@login_required
def reveal_hint_api(request, hunt_id):
    if request.method != 'POST':
        return JsonResponse({'status': 'error'}, status=405)

    hunt = get_object_or_404(TreasureHunt, id=hunt_id)
    checkpoint_id = request.POST.get('checkpoint_id')
    checkpoint = get_object_or_404(Checkpoint, id=checkpoint_id, hunt=hunt)

    prog, _ = HuntProgress.objects.get_or_create(hunt=hunt, user=request.user, checkpoint=checkpoint)
    prog.hint_revealed = True
    prog.save()

    return JsonResponse({
        'status': 'success',
        'hint': checkpoint.hint_text or "No hints available for this mystery clue.",
        'penalty': checkpoint.hint_penalty
    })

def leaderboard_view(request, hunt_id):
    hunt = get_object_or_404(TreasureHunt.objects.select_related('event'), id=hunt_id)
    scores = HuntScore.objects.filter(hunt=hunt).select_related('user', 'user__profile').order_by('-total_score', 'last_completed_at')[:50]
    return render(request, 'hunt/leaderboard.html', {
        'hunt': hunt,
        'scores': scores,
    })

def leaderboard_api(request, hunt_id):
    hunt = get_object_or_404(TreasureHunt, id=hunt_id)
    scores = HuntScore.objects.filter(hunt=hunt).select_related('user', 'user__profile').order_by('-total_score', 'last_completed_at')[:20]
    
    data = []
    for idx, s in enumerate(scores, 1):
        name = s.user.profile.team_name if (hasattr(s.user, 'profile') and s.user.profile.team_name) else (s.user.get_full_name() or s.user.username)
        data.append({
            'rank': idx,
            'name': name,
            'username': s.user.username,
            'checkpoints_completed': s.checkpoints_completed,
            'total_score': s.total_score,
            'last_time': s.last_completed_at.strftime('%H:%M:%S') if s.last_completed_at else '-'
        })
    return JsonResponse({'hunt_id': hunt.id, 'leaderboard': data})

@login_required
def qr_sheet_view(request, hunt_id):
    """
    Organizer / Testing view:
    Shows all QR codes with their clue names and simulated test actions.
    """
    hunt = get_object_or_404(TreasureHunt.objects.select_related('event'), id=hunt_id)
    checkpoints = hunt.checkpoints.all().order_by('order_num')
    
    qr_data = []
    for c in checkpoints:
        qr_data.append({
            'checkpoint': c,
            'qr_b64': c.get_qr_base64(),
        })

    return render(request, 'hunt/qr_sheet.html', {
        'hunt': hunt,
        'qr_data': qr_data,
    })
