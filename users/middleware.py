import firebase_admin.auth
from django.contrib.auth import get_user_model


class FirebaseAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.firebase_user = None
        request.firebase_uid = None

        auth_header = request.headers.get('Authorization', '')

        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1].strip()
            print(f"TOKEN RECEIVED - length: {len(token)}")
            print(f"TOKEN START: {token[:50]}")

            try:
                decoded = firebase_admin.auth.verify_id_token(
                    token,
                    check_revoked=False,
                    clock_skew_seconds=60
                )
                print(f"TOKEN VERIFIED - uid: {decoded['uid']}")

                uid = decoded['uid']
                email = decoded.get('email', '')
                username = email.split('@')[0] if email else uid

                User = get_user_model()
                user, created = User.objects.get_or_create(
                    firebase_uid=uid,
                    defaults={'email': email, 'username': username},
                )
                request.firebase_user = user
                request.firebase_uid = uid
                print(f"USER SET: {user.username}")

            except Exception as e:
                print(f"VERIFICATION FAILED: {type(e).__name__}")
                print(f"ERROR DETAILS: {str(e)}")

        return self.get_response(request)
