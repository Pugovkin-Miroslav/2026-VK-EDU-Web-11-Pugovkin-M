import json
from urllib.request import Request, urlopen

from celery import shared_task
from django.conf import settings
from django.core.cache import cache

from .sidebar import BEST_MEMBERS_KEY, POPULAR_TAGS_KEY, best_members, popular_tags


@shared_task(ignore_result=True)
def refresh_popular_tags():
    cache.set(POPULAR_TAGS_KEY, popular_tags())


@shared_task(ignore_result=True)
def refresh_best_members():
    cache.set(BEST_MEMBERS_KEY, best_members())


@shared_task(ignore_result=True)
def publish_new_answer(question_id, answer_id):
    payload = {'channel': f'questions:{question_id}', 'data': {'answer_id': answer_id}}
    request = Request(
        settings.CENTRIFUGO_PUBLISH_URL,
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'X-API-Key': settings.CENTRIFUGO_API_KEY},
    )
    with urlopen(request, timeout=5) as response:
        result = json.load(response)
    if 'error' in result:
        raise RuntimeError(f"Centrifugo publish failed: {result['error']}")
