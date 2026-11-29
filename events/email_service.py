from django.core.mail import EmailMultiAlternatives
from django.conf import settings

def send_ticket_email(registration):
    """
    Sends ticket confirmation email with embedded QR code to ANY recipient email.
    Uses Gmail SMTP (jainamsheth.2156@gmail.com).
    """
    recipient_email = registration.user.email
    if not recipient_email:
        print(f"⚠️ User {registration.user.username} has no email address.")
        return False

    event = registration.event
    ticket_code = registration.ticket_code
    qr_img_url = f"https://api.qrserver.com/v1/create-qr-code/?size=250x250&data={ticket_code}"

    subject = f"Official Entry Pass: {event.title} ({ticket_code})"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'AegisEvents <jainamsheth.2156@gmail.com>')
    to = [recipient_email]

    text_content = f"Your admission pass for {event.title} is confirmed. Ticket Code: {ticket_code}."

    html_content = f"""
    <div style="font-family: Arial, sans-serif; background: #0B0F19; color: #F8FAFC; padding: 30px; border-radius: 14px; max-width: 520px; margin: auto; border: 1px solid #1E293B;">
        <div style="text-align: center; margin-bottom: 20px;">
            <span style="background: rgba(99, 102, 241, 0.2); color: #818CF8; padding: 4px 12px; border-radius: 99px; font-size: 11px; font-weight: bold; letter-spacing: 1px;">OFFICIAL ENTRY PASS</span>
            <h2 style="color: #FFFFFF; margin: 10px 0 4px; font-size: 22px;">{event.title}</h2>
            <p style="color: #94A3B8; font-size: 13px; margin: 0;">AegisEvents Unified Platform</p>
        </div>
        
        <div style="background: #131B2E; padding: 20px; border-radius: 10px; margin: 20px 0; text-align: center; border: 1px dashed #334155;">
            <div style="font-size: 11px; color: #94A3B8; text-transform: uppercase; letter-spacing: 1px;">Admission Code</div>
            <div style="font-size: 26px; font-weight: 800; color: #38BDF8; letter-spacing: 3px; margin: 6px 0;">{ticket_code}</div>
            
            <div style="background: white; display: inline-block; padding: 12px; border-radius: 8px; margin-top: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.4);">
                <img src="{qr_img_url}" alt="Ticket QR Code" width="180" height="180" style="display: block;" />
            </div>
            <p style="color: #64748B; font-size: 12px; margin-top: 10px;">Scan at gate entrance or checkpoint radar</p>
        </div>

        <table style="width: 100%; font-size: 13px; color: #CBD5E1; line-height: 2;">
            <tr><td style="color: #64748B;">Attendee:</td><td style="font-weight: 600; text-align: right;">{registration.user.get_full_name() or registration.user.username}</td></tr>
            <tr><td style="color: #64748B;">Venue:</td><td style="font-weight: 600; text-align: right;">{event.location_name}</td></tr>
            <tr><td style="color: #64748B;">Address:</td><td style="font-weight: 600; text-align: right;">{event.venue_address}</td></tr>
            <tr><td style="color: #64748B;">Date:</td><td style="font-weight: 600; text-align: right;">{event.start_time.strftime('%b %d, %Y - %I:%M %p')}</td></tr>
            <tr><td style="color: #64748B;">Status:</td><td style="font-weight: 600; color: #34D399; text-align: right;">Confirmed & Active</td></tr>
        </table>

        <div style="margin-top: 25px; padding-top: 15px; border-top: 1px solid #1E293B; text-align: center; font-size: 11px; color: #64748B;">
            Sent via AegisEvents Platform • Host: {settings.EMAIL_HOST_USER}
        </div>
    </div>
    """

    try:
        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        print(f"✅ Ticket pass email successfully delivered to {recipient_email}!")
        return True
    except Exception as e:
        print(f"❌ Error sending email to {recipient_email}: {e}")
        return False

def send_welcome_email(user):
    """
    Sends a welcome email to newly registered users.
    """
    recipient_email = user.email
    if not recipient_email:
        return False

    subject = "Welcome to AegisEvents Platform"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'AegisEvents <jainamsheth.2156@gmail.com>')
    to = [recipient_email]

    text_content = f"Welcome aboard, {user.username}! Your AegisEvents account has been successfully created."
    role_display = user.profile.get_role_display() if hasattr(user, 'profile') else 'Participant'

    html_content = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, Arial, sans-serif; background: #0B0F19; color: #F8FAFC; padding: 30px; border-radius: 14px; max-width: 520px; margin: auto; border: 1px solid #1E293B;">
        <div style="text-align: center; margin-bottom: 20px;">
            <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #6366F1, #06B6D4); border-radius: 12px; display: inline-flex; align-items: center; justify-content: center; font-size: 16px; font-weight: bold; color: white; line-height: 50px; text-align: center; margin: 0 auto 12px; letter-spacing: 1px;">AE</div>
            <h2 style="color: #FFFFFF; margin: 0 0 6px; font-size: 24px;">Welcome to AegisEvents</h2>
            <p style="color: #94A3B8; font-size: 14px; margin: 0;">Your Account is Activated</p>
        </div>

        <div style="background: #131B2E; padding: 20px; border-radius: 10px; margin: 20px 0; border: 1px solid #1E293B;">
            <p style="color: #CBD5E1; font-size: 14px; line-height: 1.6; margin-top: 0;">
                Hello <strong>{user.get_full_name() or user.username}</strong>,
            </p>
            <p style="color: #94A3B8; font-size: 13px; line-height: 1.6;">
                Thank you for creating an account on AegisEvents. You can now explore live events, claim entry passes, and participate in GPS-geofenced Smart Treasure Hunts with encrypted QR codes.
            </p>
            <div style="margin-top: 15px; padding-top: 15px; border-top: 1px dashed #334155; font-size: 13px; color: #A5B4FC;">
                <strong>Username:</strong> {user.username}<br>
                <strong>Role:</strong> {role_display}
            </div>
        </div>

        <div style="text-align: center; margin-top: 25px;">
            <a href="http://127.0.0.1:8080/" style="background: linear-gradient(135deg, #6366F1, #4338CA); color: white; padding: 10px 24px; border-radius: 8px; text-decoration: none; font-weight: bold; font-size: 14px; display: inline-block;">
                Explore Events & Hunts →
            </a>
        </div>

        <div style="margin-top: 25px; padding-top: 15px; border-top: 1px solid #1E293B; text-align: center; font-size: 11px; color: #64748B;">
            Sent by AegisEvents Platform • Host: {settings.EMAIL_HOST_USER}
        </div>
    </div>
    """

    try:
        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        print(f"Welcome email sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"Error sending welcome email to {recipient_email}: {e}")
        return False


def send_verification_otp_email(user, otp_code):
    """
    Sends a 6-digit verification code to verify user email address.
    Zero-emoji, clean corporate styling.
    """
    recipient_email = user.email
    if not recipient_email:
        return False

    subject = f"Your AegisEvents Verification Code: {otp_code}"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'AegisEvents <jainamsheth.2156@gmail.com>')
    to = [recipient_email]

    text_content = f"Your AegisEvents email verification code is: {otp_code}. Valid for 10 minutes."

    html_content = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0B0F19; color: #F8FAFC; padding: 32px; border-radius: 14px; max-width: 500px; margin: auto; border: 1px solid #1E293B;">
        <div style="text-align: center; margin-bottom: 24px;">
            <div style="width: 48px; height: 48px; background: linear-gradient(135deg, #6366F1, #06B6D4); border-radius: 12px; display: inline-flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 800; color: white; line-height: 48px; text-align: center; margin: 0 auto 12px; letter-spacing: 1px;">AE</div>
            <h2 style="color: #FFFFFF; margin: 0 0 6px; font-size: 22px; font-weight: 700;">Verify Your Email Address</h2>
            <p style="color: #94A3B8; font-size: 13px; margin: 0;">AegisEvents Account Security</p>
        </div>

        <div style="background: #131B2E; padding: 24px; border-radius: 12px; margin: 20px 0; border: 1px solid #1E293B; text-align: center;">
            <p style="color: #CBD5E1; font-size: 14px; line-height: 1.5; margin-top: 0;">
                Hello <strong>{user.get_full_name() or user.username}</strong>, please enter this single-use code to verify your email address and activate your account:
            </p>

            <div style="background: #0B0F19; border: 1px solid #334155; border-radius: 8px; padding: 14px 20px; display: inline-block; margin: 16px auto; font-family: 'Space Grotesk', monospace; font-size: 28px; font-weight: 800; letter-spacing: 8px; color: #38BDF8;">
                {otp_code}
            </div>

            <p style="color: #64748B; font-size: 12px; margin-bottom: 0;">
                This code will expire in 10 minutes. If you did not initiate this request, you can safely ignore this email.
            </p>
        </div>

        <div style="margin-top: 25px; padding-top: 15px; border-top: 1px solid #1E293B; text-align: center; font-size: 11px; color: #64748B;">
            AegisEvents Security Service • Delivered via SMTP: {settings.EMAIL_HOST_USER}
        </div>
    </div>
    """

    try:
        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        print(f"Verification OTP email sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"Error sending OTP to {recipient_email}: {e}")
        return False


