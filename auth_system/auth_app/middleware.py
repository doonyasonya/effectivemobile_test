from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from .models import User


class AuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        print(f"DEBUG MIDDLEWARE: Auth header: {auth_header}")
        
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            print(f"DEBUG MIDDLEWARE: Token: {token[:50]}...")
            
            try:
                decoded_token = UntypedToken(token)
                user_id = decoded_token['user_id']
                print(f"DEBUG MIDDLEWARE: User ID from token: {user_id}")
                
                user = User.objects.get(id=user_id, is_active=True)
                role_name = user.role.name if user.role else 'No role'
                print(f"DEBUG MIDDLEWARE: User found: {user.email}")
                print(f"DEBUG MIDDLEWARE: Role: {role_name}")
                
                request.user = user
                print(f"DEBUG MIDDLEWARE: User set to: {request.user}")
            except (InvalidToken, TokenError, User.DoesNotExist) as e:
                print(f"DEBUG MIDDLEWARE: Token error: {e}")
                request.user = None
        else:
            print("DEBUG MIDDLEWARE: No auth header or invalid format")
            request.user = None
            
        print(f"DEBUG MIDDLEWARE: Final user: {request.user}")
        response = self.get_response(request)
        return response
