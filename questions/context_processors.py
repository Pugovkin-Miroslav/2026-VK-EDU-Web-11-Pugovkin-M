from django.core.cache import cache

from .sidebar import BEST_MEMBERS_KEY, POPULAR_TAGS_KEY, best_members, popular_tags


def sidebar(request):
    return {
        'popular_tags': cache.get_or_set(POPULAR_TAGS_KEY, popular_tags),
        'best_members': cache.get_or_set(BEST_MEMBERS_KEY, best_members),
    }
