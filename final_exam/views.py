from datetime import timedelta
from uuid import UUID

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .models import Attempt, Exam


def finish(attempt, now):
    attempt.score = sum(
        set(attempt.answers.get(q['id'], [])) == set(q['correct'])
        for q in attempt.questions
    )
    attempt.finished = now
    attempt.save(update_fields=['score', 'finished'])


@login_required(login_url='login')
@never_cache
@require_http_methods(['GET', 'POST'])
def exam_page(request, exam_id):
    exam = get_object_or_404(Exam.objects.select_related('level'), pk=exam_id, published=True)
    action = request.POST.get('action', '')
    with transaction.atomic():
        attempt = Attempt.objects.select_for_update().filter(exam=exam, student=request.user).first()
        now = timezone.now()
        if attempt is None:
            if request.method == 'GET':
                return render(request, 'final_exam/start.html', {'exam': exam})
            if action != 'start':
                raise PermissionDenied
            questions = []
            for q in exam.level.questions.order_by('pk').prefetch_related('answers'):
                answers = list(q.answers.all())
                correct = [str(a.pk) for a in answers if a.is_correct]
                if len(answers) < 2 or not correct:
                    return render(request, 'final_exam/start.html', {'exam': exam, 'error': 'Проверьте варианты ответов в админке.'}, status=400)
                questions.append({'id': str(q.pk), 'text': q.text, 'options': [{'id': str(a.pk), 'text': a.text} for a in answers], 'correct': correct})
            if not questions or not exam.minutes:
                return render(request, 'final_exam/start.html', {'exam': exam, 'error': 'Нужны вопросы и ненулевой лимит времени.'}, status=400)
            Attempt.objects.get_or_create(exam=exam, student=request.user, defaults={'questions': questions, 'deadline': now + timedelta(minutes=exam.minutes)})
            return redirect('final_exam:page', exam_id=exam.pk)

        if not attempt.finished and now >= attempt.deadline:
            finish(attempt, now)

        if request.method == 'POST' and action in ('warning', 'save'):
            if attempt.finished:
                return JsonResponse({'finished': True})
            if action == 'warning':
                try:
                    event_id = str(UUID(request.POST.get('event', '')))
                except ValueError:
                    return JsonResponse({'error': 'Недопустимое событие'}, status=400)
                if event_id not in attempt.warnings:
                    attempt.warnings[event_id] = timezone.localtime(now).strftime('%d.%m.%Y %H:%M:%S')
                    attempt.save(update_fields=['warnings'])
                return JsonResponse({'count': len(attempt.warnings)})

        if request.method == 'POST' and action in ('save', 'finish') and not attempt.finished:
            selections = {}
            for q in attempt.questions:
                values = request.POST.getlist('q_' + q['id'])
                allowed = {a['id'] for a in q['options']}
                if set(values) - allowed or len(values) != len(set(values)) or (len(q['correct']) == 1 and len(values) > 1):
                    return JsonResponse({'error': 'Недопустимые ответы'}, status=400)
                selections[q['id']] = values
            attempt.answers = selections
            attempt.save(update_fields=['answers'])
            if action == 'save':
                return JsonResponse({'saved': True})
            finish(attempt, now)

        if request.method == 'POST':
            return redirect('final_exam:page', exam_id=exam.pk)

    if attempt.finished:
        raw = round(100 * attempt.score / len(attempt.questions), 2)
        penalty = 10 * len(attempt.warnings)
        return render(request, 'final_exam/result.html', {'exam': exam, 'attempt': attempt, 'raw': raw, 'penalty': penalty, 'final': max(0, raw - penalty), 'events': sorted(attempt.warnings.values(), key=lambda s: (s[6:10], s[3:5], s[:2], s[11:]))})
    rows = []
    for q in attempt.questions:
        selected = attempt.answers.get(q['id'], [])
        rows.append({'id': q['id'], 'text': q['text'], 'multiple': len(q['correct']) > 1, 'options': [{**a, 'checked': a['id'] in selected} for a in q['options']]})
    return render(request, 'final_exam/take.html', {'exam': exam, 'rows': rows, 'remaining': max(0, int((attempt.deadline - timezone.now()).total_seconds() * 1000)), 'count': len(attempt.warnings)})

@login_required(login_url="login")
@require_http_methods(["GET"])
def exam_list(request):
    exams = Exam.objects.select_related("level").filter(published=True)
    return render(request, "final_exam/list.html", {"exams": exams})
