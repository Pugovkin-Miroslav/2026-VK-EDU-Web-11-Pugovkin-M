from django.shortcuts import get_object_or_404, render

from .models import Answer, Question, Tag
from .pagination import ANSWERS_PER_PAGE, QUESTIONS_PER_PAGE, pagination_context


def _render_list(request, template, questions, **context):
    page_context = pagination_context(questions, request, per_page=QUESTIONS_PER_PAGE)
    return render(request, template, {**page_context, **context})


def index(request):
    return _render_list(request, 'questions/index.html', Question.objects.newest())


def hot(request):
    return _render_list(request, 'questions/hot.html', Question.objects.popular())


def tag(request, slug):
    selected_tag = get_object_or_404(Tag, slug=slug)
    questions = Question.objects.for_tag(selected_tag)
    return _render_list(request, 'questions/tag.html', questions, tag=selected_tag)


def detail(request, pk):
    question = get_object_or_404(Question.objects.with_card_data(), pk=pk)
    context = pagination_context(
        Answer.objects.for_question(question), request, per_page=ANSWERS_PER_PAGE,
    )
    return render(request, 'questions/question.html', {'question': question, **context})


def ask(request):
    return render(request, 'questions/ask.html')
