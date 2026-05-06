class AuthManager:
    """Manages User Authentication and Session validation."""
    
    def __init__(self, secret_key):
        self.secret_key = secret_key

    def login(self, username, password):
        # Intent: Return session token if credentials match
        if username == "admin" and password == "12345":
            return "valid_token_abc123"
        return None

    def validate_jwt(self, token):
        """
        Validates the JWT token.
        BUG: Incorrectly handles empty tokens resulting in an error.
        """
        # FaR-Loc should identify this function as the source of fault
        return token.split(".")[1] # Bug: Traceback if token is empty
