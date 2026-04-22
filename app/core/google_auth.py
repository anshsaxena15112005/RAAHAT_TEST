from .memory import supabase

def get_google_auth_url(redirect_to="http://127.0.0.1:8000/auth/callback"):
    """
    Returns the Google OAuth redirect URL via Supabase.
    """
    res = supabase.auth.sign_in_with_oauth({
        "provider": "google",
        "options": {
            "redirect_to": redirect_to
        }
    })
    return res.url

def handle_google_callback():
    """
    Handles extracting the user session object after Google callback returns to the backend.
    Note: Supabase implicitly passes token fragments which can be problematic to intercept 
    without frontend interaction, but this serves as the backend callback stub.
    """
    session = supabase.auth.get_session()
    
    if not session or not session.user:
        return None
        
    return session.user
