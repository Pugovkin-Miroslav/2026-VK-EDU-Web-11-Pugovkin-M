from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import OuterRef, Subquery, Sum
from django.db.models.functions import Coalesce, Greatest
from django.utils import timezone

from .models import Answer, Question, Tag

POPULAR_TAGS_KEY = 'sidebar:popular_tags'
BEST_MEMBERS_KEY = 'sidebar:best_members'


def popular_tags():
    return list(Tag.objects.popular().values('name', 'slug'))


def best_members():
    now = timezone.now()
    week = (now - timedelta(days=7), now)

    def best_rating(model):
        publications = (
            model.objects.filter(author_id=OuterRef('pk'), created_at__range=week)
            .values('pk')
            .annotate(rating=Coalesce(Sum('likes__value'), 0))
            .order_by('-rating')
        )
        return Subquery(publications.values('rating')[:1])

    # PostgreSQL ignores NULL in GREATEST when only one publication type exists.
    members = (
        get_user_model().objects
        .alias(best=Greatest(best_rating(Question), best_rating(Answer)))
        .filter(best__isnull=False)
        .order_by('-best', 'pk')
        .only('username', 'first_name', 'last_name')[:10]
    )
    return [member.get_full_name() or member.username for member in members]
