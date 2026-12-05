import base64
import hmac
import json
import time

from django.conf import settings


def _base64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=')


def connection_token(user):
    header = _base64url(b'{"alg":"HS256","typ":"JWT"}')
    claims = {'sub': str(user.pk) if user.is_authenticated else '', 'exp': int(time.time()) + 600}
    payload = _base64url(json.dumps(claims).encode())
    message = header + b'.' + payload
    signature = hmac.digest(settings.CENTRIFUGO_TOKEN_SECRET.encode(), message, 'sha256')
    return (message + b'.' + _base64url(signature)).decode('ascii')
