from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from email_validator import validate_email, EmailNotValidError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_email_real(email: str):
    """Checks if an email is syntactically correct and the domain has MX records."""
    try:
        # check_deliverability=True pings the DNS to see if the domain exists
        email_info = validate_email(email, check_deliverability=True)
        return True, email_info.normalized
    except EmailNotValidError as e:
        return False, str(e)
    
def get_password_hash(password: str) -> str:
    """Hashes a password using bcrypt."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a hashed password."""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except UnknownHashError:
        return plain_password == hashed_password