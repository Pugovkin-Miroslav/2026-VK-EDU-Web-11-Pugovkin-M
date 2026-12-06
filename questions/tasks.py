import json
from urllib.request import Request, urlopen

from celery import shared_task
from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail

from .models import Answer
from .sidebar import BEST_MEMBERS_KEY, POPULAR_TAGS_KEY, best_members, popular_tags


@shared_task(ignore_result=True)
def refresh_popular_tags():
    cache.set(POPULAR_TAGS_KEY, popular_tags())


@shared_task(ignore_result=True)
def refresh_best_members():
    cache.set(BEST_MEMBERS_KEY, best_members())


@shared_task(ignore_result=True)
def send_answer_email(answer_id):
    answer = Answer.objects.select_related('question__author').filter(pk=answer_id).first()
    if answer is None or not answer.question.author.email:
        return

    question = answer.question
    title = ' '.join(question.title.splitlines())
    url = f'{settings.SITE_URL}{question.get_absolute_url()}'
    send_mail(
        subject=f'Новый ответ на вопрос «{title}»',
        message=f'На ваш вопрос «{title}» появился новый ответ.\n\n{url}',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[question.author.email],
    )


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
