import re
import socket
try:
    import dns.resolver
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False

DISPOSABLE_DOMAINS = {
    'mailinator.com', '10minutemail.com', 'tempmail.com', 'guerrillamail.com',
    'trashmail.com', 'yopmail.com', 'getairmail.com', 'sharklasers.com',
    'dispostable.com', 'fakeinbox.com', 'mohmal.com', 'throwawaymail.com',
    'maildrop.cc', 'temp-mail.org', 'crazymailing.com', 'mytemp.email',
}

def validate_email_server(email):
    """
    Validates:
    1. Email format / syntax
    2. Disposable / temporary email blocking
    3. Active Mail Server (MX / DNS record check)
    Returns (is_valid: bool, error_message: str or None)
    """
    email = (email or '').strip().lower()
    if not email:
        return False, "Email address is required."

    # 1. Format check
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not re.match(email_regex, email):
        return False, "Please enter a valid email format (e.g., yourname@domain.com)."

    parts = email.split('@')
    if len(parts) != 2:
        return False, "Invalid email structure."

    username, domain = parts

    # 2. Disposable domain check
    if domain in DISPOSABLE_DOMAINS:
        return False, f"Temporary or disposable email domains (@{domain}) are not allowed. Please provide an active personal or organization email."

    # 3. Server MX Record validation
    if DNS_AVAILABLE:
        try:
            # Query DNS for Mail Exchange (MX) records
            mx_records = dns.resolver.resolve(domain, 'MX', lifetime=5.0)
            if not mx_records or len(mx_records) == 0:
                # Fallback to A record
                dns.resolver.resolve(domain, 'A', lifetime=4.0)
        except (dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
            return False, f"The email domain '@{domain}' does not exist. Please check for spelling mistakes."
        except dns.resolver.NoAnswer:
            # Domain exists but no MX record; check if A record exists
            try:
                dns.resolver.resolve(domain, 'A', lifetime=4.0)
            except Exception:
                return False, f"The domain '@{domain}' has no active mail server to receive emails."
        except dns.resolver.Timeout:
            # DNS timeout - fallback to socket
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False, f"Unable to reach mail servers for '@{domain}'. Please verify your email domain."
        except Exception:
            # Network fallback
            try:
                socket.gethostbyname(domain)
            except socket.gaierror:
                return False, f"Mail server for '@{domain}' could not be resolved."
    else:
        # Fallback to socket gethostbyname if dnspython is unavailable
        try:
            socket.gethostbyname(domain)
        except socket.gaierror:
            return False, f"The email domain '@{domain}' is unreachable. Please provide a valid email."

    return True, None
