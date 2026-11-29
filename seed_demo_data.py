import os
import django
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import UserProfile
from events.models import Event, EventRegistration
from hunt.models import TreasureHunt, Checkpoint, HuntProgress, HuntScore

def seed():
    print("🌱 Starting database seeding...")

    # 1. Create Superuser & Demo Users
    admin_user, _ = User.objects.get_or_create(username='admin', defaults={'email': 'admin@aegis.io', 'is_staff': True, 'is_superuser': True})
    admin_user.set_password('admin123')
    admin_user.save()
    admin_user.profile.role = 'admin'
    admin_user.profile.team_name = 'HQ Operations'
    admin_user.profile.save()

    hunter1, _ = User.objects.get_or_create(username='hunter1', defaults={'email': 'hunter1@aegis.io', 'first_name': 'Alex', 'last_name': 'Mercer'})
    hunter1.set_password('hunter123')
    hunter1.save()
    hunter1.profile.role = 'participant'
    hunter1.profile.team_name = 'CyberWolves'
    hunter1.profile.save()

    hunter2, _ = User.objects.get_or_create(username='phoenix', defaults={'email': 'phoenix@aegis.io', 'first_name': 'Maya', 'last_name': 'Lin'})
    hunter2.set_password('phoenix123')
    hunter2.save()
    hunter2.profile.role = 'participant'
    hunter2.profile.team_name = 'NeonRiders'
    hunter2.profile.save()

    print("✅ Users created (admin: admin123 | hunter1: hunter123 | phoenix: phoenix123)")

    now = timezone.now()

    # 2. Event 1: CyberQuest 2026 (Treasure Hunt Event)
    ev1, _ = Event.objects.get_or_create(
        title="CyberQuest 2026: Campus Geofence Mystery Hunt",
        defaults={
            'category': 'treasure_hunt',
            'description': (
                "Step into the future of physical and digital mystery games. Armed with your smartphone, "
                "follow cryptographic riddles that lead to physical landmark checkpoints across the area. "
                "Each checkpoint is protected by dual verification: GPS geofencing perimeter checks and encrypted QR markers. "
                "Solve riddles, scan codes, climb the live leaderboard, and claim glory!"
            ),
            'location_name': 'Metropolis Tech Campus & Central Plaza',
            'venue_address': '42 Innovation Parkway, Sector 5',
            'banner_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=1200&q=80',
            'start_time': now + timedelta(days=1),
            'end_time': now + timedelta(days=2),
            'is_paid': False,
            'price': 0.00,
            'capacity': 250,
            'created_by': admin_user,
        }
    )

    # 3. Event 2: Global AI & Dev Summit 2026 (Paid Event)
    ev2, _ = Event.objects.get_or_create(
        title="Global AI & Software Architecture Summit 2026",
        defaults={
            'category': 'tech',
            'description': (
                "Join 1,000+ top software architects, AI researchers, and engineers for 3 days of deep technical "
                "sessions, keynotes, hands-on workshops, and networking. All passes include digital entry QR badge, "
                "catered luncheon, and access to recorded session masterclasses."
            ),
            'location_name': 'Grand Silicon Convention Center',
            'venue_address': '800 West Bayfront Avenue, Hall A-C',
            'banner_url': 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=1200&q=80',
            'start_time': now + timedelta(days=7),
            'end_time': now + timedelta(days=9),
            'is_paid': True,
            'price': 49.00,
            'capacity': 500,
            'created_by': admin_user,
        }
    )

    # 4. Event 3: Neon Beats Music & Cultural Fest
    ev3, _ = Event.objects.get_or_create(
        title="Neon Beats Music & Cyber Cultural Fest",
        defaults={
            'category': 'cultural',
            'description': (
                "An unforgettable evening of synthwave, electronic live performances, visual projection mapping, "
                "indie food trucks, and interactive digital art installations under the neon sky."
            ),
            'location_name': 'Skyline Amphitheater',
            'venue_address': '102 Riverfront Promenade',
            'banner_url': 'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1200&q=80',
            'start_time': now + timedelta(days=14),
            'end_time': now + timedelta(days=15),
            'is_paid': True,
            'price': 25.00,
            'capacity': 1200,
            'created_by': admin_user,
        }
    )
    print("✅ Events created (Free & Paid)")

    # 5. Create Treasure Hunt for Event 1
    hunt, _ = TreasureHunt.objects.get_or_create(
        event=ev1,
        defaults={
            'title': "The Enigma Protocol: Grand Campus Hunt",
            'description': "Decipher the lost algorithms by tracking encrypted coordinates and deciphering historical riddles.",
            'is_active': True,
            'hunt_mode': 'sequential',
        }
    )

    # 6. Create Checkpoints
    checkpoints_data = [
        {
            'order_num': 1,
            'title': "The Pillar of Time",
            'clue_text': "I have no voice, but I tell of hours gone. Look where shadows measure the noontime sun beside the ancient dial.",
            'hint_text': "Search near the Sundial monument outside the library courtyard.",
            'hint_penalty': 15,
            'latitude': 28.613939,
            'longitude': 77.209021,
            'radius_meters': 50,
            'qr_token': 'HUNT-CHK-TIMEPILLAR-901',
            'points': 100,
        },
        {
            'order_num': 2,
            'title': "The Whispering Waters",
            'clue_text': "Liquid crystal dancing in stone arcs. Where droplets splash and ripples form, look under the bronze dragon fountain.",
            'hint_text': "The central botanical garden water fountain pool.",
            'hint_penalty': 20,
            'latitude': 28.614500,
            'longitude': 77.210200,
            'radius_meters': 45,
            'qr_token': 'HUNT-CHK-WATERS-842',
            'points': 150,
        },
        {
            'order_num': 3,
            'title': "The Glass Citadel",
            'clue_text': "Thousands of lights flicker within silicon brains. Find the entrance of transparent walls where algorithms are born.",
            'hint_text': "The main foyer entrance of the Computer Science Innovation Center.",
            'hint_penalty': 25,
            'latitude': 28.615200,
            'longitude': 77.211500,
            'radius_meters': 40,
            'qr_token': 'HUNT-CHK-CITADEL-319',
            'points': 200,
        },
        {
            'order_num': 4,
            'title': "The Summit of Echoes",
            'clue_text': "Climb to where the birds rest and look down on the quad. The final lock awaits beneath the panoramic glass dome.",
            'hint_text': "The rooftop observatory terrace of the Student Union building.",
            'hint_penalty': 30,
            'latitude': 28.616000,
            'longitude': 77.212800,
            'radius_meters': 50,
            'qr_token': 'HUNT-CHK-SUMMIT-777',
            'points': 300,
        },
    ]

    for c_data in checkpoints_data:
        c, created = Checkpoint.objects.get_or_create(
            hunt=hunt,
            order_num=c_data['order_num'],
            defaults=c_data
        )

    print("✅ 4 Checkpoints with GPS geofences and QR codes initialized")

    # 7. Register Users & Seed Leaderboard
    # Register Hunter 1 (Completed 2 checkpoints)
    reg1, _ = EventRegistration.objects.get_or_create(event=ev1, user=hunter1, defaults={'payment_status': 'confirmed'})
    c1 = hunt.checkpoints.get(order_num=1)
    c2 = hunt.checkpoints.get(order_num=2)

    HuntProgress.objects.get_or_create(
        hunt=hunt, user=hunter1, checkpoint=c1,
        defaults={'is_completed': True, 'score_earned': 100, 'completed_at': now - timedelta(hours=2)}
    )
    HuntProgress.objects.get_or_create(
        hunt=hunt, user=hunter1, checkpoint=c2,
        defaults={'is_completed': True, 'score_earned': 150, 'completed_at': now - timedelta(minutes=40)}
    )
    HuntScore.objects.update_or_create(
        hunt=hunt, user=hunter1,
        defaults={'total_score': 250, 'checkpoints_completed': 2, 'last_completed_at': now - timedelta(minutes=40)}
    )

    # Register Phoenix (Completed 1 checkpoint)
    reg2, _ = EventRegistration.objects.get_or_create(event=ev1, user=hunter2, defaults={'payment_status': 'confirmed'})
    HuntProgress.objects.get_or_create(
        hunt=hunt, user=hunter2, checkpoint=c1,
        defaults={'is_completed': True, 'score_earned': 85, 'hint_revealed': True, 'completed_at': now - timedelta(hours=1)}
    )
    HuntScore.objects.update_or_create(
        hunt=hunt, user=hunter2,
        defaults={'total_score': 85, 'checkpoints_completed': 1, 'last_completed_at': now - timedelta(hours=1)}
    )

    # Register admin for the summit
    EventRegistration.objects.get_or_create(event=ev2, user=admin_user, defaults={'payment_status': 'paid'})

    print("✅ Leaderboard scores & registrations seeded successfully!")
    print("\n🎉 All database setup complete!")

if __name__ == '__main__':
    seed()
