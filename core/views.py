from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q, Sum, Count
from datetime import date, timedelta
from .forms import StudentProfileForm, ResourceForm, BuddySearchForm, StudyGroupForm, GroupResourceForm
from .models import StudentProfile, Resource, Message, StudyGroup, GroupMessage, GroupResource, StudySession, StudyStreak

def update_user_streak(user):
    streak, created = StudyStreak.objects.get_or_create(user=user)
    streak.update_streak()

def signup_view(request):
    error = None
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
        else:
            error = 'Password kamzor hai ya username already exist karta hai!'
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form, 'error': error})

def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            update_user_streak(user)
            return redirect('home')
        else:
            error = 'Username ya password galat hai!'
    return render(request, 'login.html', {'error': error})

def logout_view(request):
    logout(request)
    return redirect('login')

def home_view(request):
    stats = {
        'total_users': User.objects.count(),
        'total_resources': Resource.objects.count(),
        'total_messages': Message.objects.count(),
        'total_profiles': StudentProfile.objects.count(),
        'total_groups': StudyGroup.objects.count(),
    }
    user_stats = None
    streak = None
    notifications = []
    if request.user.is_authenticated:
        update_user_streak(request.user)
        # User analytics
        total_sessions = StudySession.objects.filter(user=request.user).count()
        total_minutes = StudySession.objects.filter(user=request.user).aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
        messages_sent = Message.objects.filter(sender=request.user).count()
        resources_uploaded = Resource.objects.filter(uploaded_by=request.user).count()
        groups_joined = request.user.joined_groups.count()
        user_stats = {
            'total_sessions': total_sessions,
            'total_hours': round(total_minutes / 60, 1),
            'total_minutes': total_minutes,
            'messages_sent': messages_sent,
            'resources_uploaded': resources_uploaded,
            'groups_joined': groups_joined,
        }
        # Streak
        streak, _ = StudyStreak.objects.get_or_create(user=request.user)
        # Notifications — unread messages
        unread_messages = Message.objects.filter(receiver=request.user, is_read=False).order_by('-timestamp')[:5]
        for msg in unread_messages:
            notifications.append({
                'type': 'message',
                'text': f'New message from {msg.sender.username}',
                'link': f'/chat/{msg.sender.id}/',
                'time': msg.timestamp,
            })
    return render(request, 'home.html', {
        'stats': stats,
        'user_stats': user_stats,
        'streak': streak,
        'notifications': notifications,
    })

@login_required
def profile_view(request):
    try:
        profile = request.user.studentprofile
    except:
        profile = None
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            p = form.save(commit=False)
            p.user = request.user
            p.save()
            return redirect('home')
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, 'profile.html', {'form': form})

@login_required
def find_buddies(request):
    try:
        my_profile = request.user.studentprofile
    except:
        return redirect('profile')
    search_form = BuddySearchForm(request.GET)
    all_profiles = StudentProfile.objects.exclude(user=request.user)
    if search_form.is_valid():
        course = search_form.cleaned_data.get('course')
        semester = search_form.cleaned_data.get('semester')
        study_time = search_form.cleaned_data.get('study_time')
        if course:
            all_profiles = all_profiles.filter(courses__icontains=course)
        if semester:
            all_profiles = all_profiles.filter(semester=semester)
        if study_time:
            all_profiles = all_profiles.filter(study_time=study_time)
    matches = []
    for profile in all_profiles:
        score = 0
        my_courses = set(my_profile.courses.lower().split(','))
        their_courses = set(profile.courses.lower().split(','))
        common_courses = my_courses & their_courses
        score += len(common_courses) * 3
        if my_profile.study_time == profile.study_time:
            score += 2
        if my_profile.availability.lower() == profile.availability.lower():
            score += 1
        matches.append({'profile': profile, 'score': score})
    matches = sorted(matches, key=lambda x: x['score'], reverse=True)
    return render(request, 'buddies.html', {'matches': matches, 'search_form': search_form})

@login_required
def resources_view(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            Resource(
                uploaded_by=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
                subject=form.cleaned_data['subject'],
                file=form.cleaned_data['file'],
            ).save()
            return redirect('resources')
    else:
        form = ResourceForm()
    all_resources = Resource.objects.all().order_by('-uploaded_at')
    return render(request, 'resources.html', {'form': form, 'resources': all_resources})

@login_required
def pomodoro_view(request):
    return render(request, 'pomodoro.html')

@login_required
def log_session(request):
    if request.method == 'POST':
        duration = int(request.POST.get('duration', 25))
        StudySession.objects.create(user=request.user, duration_minutes=duration)
        update_user_streak(request.user)
    return redirect('home')

@login_required
def chat_view(request, receiver_id):
    receiver = get_object_or_404(User, id=receiver_id)
    # Mark messages as read
    Message.objects.filter(sender=receiver, receiver=request.user, is_read=False).update(is_read=True)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, receiver=receiver, content=content)
            return redirect('chat', receiver_id=receiver_id)
    messages_list = (
        Message.objects.filter(sender=request.user, receiver=receiver) |
        Message.objects.filter(sender=receiver, receiver=request.user)
    ).order_by('timestamp')
    return render(request, 'chat.html', {'receiver': receiver, 'messages_list': messages_list})

@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    results = {'buddies': [], 'resources': [], 'groups': []}
    if query:
        # Buddies search
        profiles = StudentProfile.objects.filter(
            Q(user__username__icontains=query) |
            Q(courses__icontains=query) |
            Q(college__icontains=query)
        ).exclude(user=request.user)
        results['buddies'] = profiles[:6]
        # Resources search
        resources = Resource.objects.filter(
            Q(title__icontains=query) |
            Q(subject__icontains=query) |
            Q(description__icontains=query)
        )
        results['resources'] = resources[:6]
        # Groups search
        groups = StudyGroup.objects.filter(
            Q(name__icontains=query) |
            Q(subject__icontains=query) |
            Q(description__icontains=query)
        )
        results['groups'] = groups[:6]
    return render(request, 'search.html', {'query': query, 'results': results})

@login_required
def leaderboard_view(request):
    # Top users by study sessions
    top_by_sessions = StudySession.objects.values('user').annotate(
        total_sessions=Count('id'),
        total_minutes=Sum('duration_minutes')
    ).order_by('-total_minutes')[:10]

    leaderboard = []
    for i, entry in enumerate(top_by_sessions):
        try:
            user = User.objects.get(id=entry['user'])
            profile = user.studentprofile
            college = profile.college
        except:
            college = 'N/A'
        leaderboard.append({
            'rank': i + 1,
            'user': user,
            'college': college,
            'total_sessions': entry['total_sessions'],
            'total_hours': round(entry['total_minutes'] / 60, 1),
            'total_minutes': entry['total_minutes'],
        })

    # Top streaks
    top_streaks = StudyStreak.objects.order_by('-current_streak')[:5]

    # My rank
    my_rank = None
    my_stats = None
    my_minutes = StudySession.objects.filter(user=request.user).aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
    all_minutes = list(StudySession.objects.values('user').annotate(total=Sum('duration_minutes')).order_by('-total'))
    for i, entry in enumerate(all_minutes):
        if entry['user'] == request.user.id:
            my_rank = i + 1
            my_stats = {'total_hours': round(entry['total'] / 60, 1), 'total_minutes': entry['total']}
            break

    return render(request, 'leaderboard.html', {
        'leaderboard': leaderboard,
        'top_streaks': top_streaks,
        'my_rank': my_rank,
        'my_stats': my_stats,
    })

@login_required
def analytics_view(request):
    # Last 7 days sessions
    today = date.today()
    last_7_days = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        sessions = StudySession.objects.filter(user=request.user, date=day)
        total_min = sessions.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
        last_7_days.append({
            'day': day.strftime('%a'),
            'date': day.strftime('%d %b'),
            'minutes': total_min,
            'hours': round(total_min / 60, 1),
            'sessions': sessions.count(),
        })

    # All time stats
    total_sessions = StudySession.objects.filter(user=request.user).count()
    total_minutes = StudySession.objects.filter(user=request.user).aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
    streak, _ = StudyStreak.objects.get_or_create(user=request.user)
    messages_sent = Message.objects.filter(sender=request.user).count()
    resources_uploaded = Resource.objects.filter(uploaded_by=request.user).count()
    groups_joined = request.user.joined_groups.count()
    buddies_chatted = Message.objects.filter(sender=request.user).values('receiver').distinct().count()

    return render(request, 'analytics.html', {
        'last_7_days': last_7_days,
        'total_sessions': total_sessions,
        'total_minutes': total_minutes,
        'total_hours': round(total_minutes / 60, 1),
        'streak': streak,
        'messages_sent': messages_sent,
        'resources_uploaded': resources_uploaded,
        'groups_joined': groups_joined,
        'buddies_chatted': buddies_chatted,
    })

# ============ GROUP VIEWS ============

@login_required
def group_list(request):
    all_groups = StudyGroup.objects.all().order_by('-created_at')
    my_groups = StudyGroup.objects.filter(members=request.user)
    search = request.GET.get('search', '')
    if search:
        all_groups = all_groups.filter(name__icontains=search) | all_groups.filter(subject__icontains=search)
    return render(request, 'groups/group_list.html', {
        'all_groups': all_groups,
        'my_groups': my_groups,
        'search': search,
    })

@login_required
def group_create(request):
    if request.method == 'POST':
        form = StudyGroupForm(request.POST)
        if form.is_valid():
            group = form.save(commit=False)
            group.created_by = request.user
            group.save()
            group.members.add(request.user)
            return redirect('group_detail', group_id=group.id)
    else:
        form = StudyGroupForm()
    return render(request, 'groups/group_create.html', {'form': form})

@login_required
def group_detail(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id)
    is_member = request.user in group.members.all()
    messages = group.messages.order_by('timestamp')
    resources = group.resources.order_by('-uploaded_at')
    resource_form = GroupResourceForm()
    if request.method == 'POST':
        if not is_member:
            return redirect('group_detail', group_id=group_id)
        if 'message' in request.POST:
            content = request.POST.get('content', '').strip()
            if content:
                GroupMessage.objects.create(group=group, sender=request.user, content=content)
            return redirect('group_detail', group_id=group_id)
        if 'resource' in request.POST:
            resource_form = GroupResourceForm(request.POST, request.FILES)
            if resource_form.is_valid():
                r = resource_form.save(commit=False)
                r.group = group
                r.uploaded_by = request.user
                r.save()
            return redirect('group_detail', group_id=group_id)
    return render(request, 'groups/group_detail.html', {
        'group': group,
        'is_member': is_member,
        'messages': messages,
        'resources': resources,
        'resource_form': resource_form,
        'members': group.members.all(),
    })

@login_required
def group_join(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id)
    if group.group_type == 'open':
        group.members.add(request.user)
    return redirect('group_detail', group_id=group_id)

@login_required
def group_leave(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id)
    if request.user != group.created_by:
        group.members.remove(request.user)
    return redirect('group_list')

@login_required
def group_delete(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id, created_by=request.user)
    if request.method == 'POST':
        group.delete()
        return redirect('group_list')
    return redirect('group_detail', group_id=group_id)

@login_required
def group_video(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id)
    is_member = request.user in group.members.all()
    if not is_member:
        return redirect('group_detail', group_id=group_id)
    room_name = f"studybuddy-group-{group_id}-{group.name.replace(' ', '-').lower()}"
    return render(request, 'groups/group_video.html', {
        'group': group,
        'room_name': room_name,
        'username': request.user.username,
    })
@login_required
def delete_resource(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id, uploaded_by=request.user)
    if request.method == 'POST':
        resource.file.delete(save=False)
        resource.delete()
    return redirect('resources')
    
@login_required
def delete_resource(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id, uploaded_by=request.user)
    if request.method == 'POST':
        resource.file.delete(save=False)
        resource.delete()
    return redirect('resources')

import random
import string
from django.utils import timezone
# pyrefly: ignore [missing-import]
from .models import (FlashcardDeck, Flashcard, Doubt, DoubtAnswer,Syllabus, SyllabusTopic, Badge, StudyRoom, Assignment)


def award_badges(user):
    """Check and award badges based on user activity."""
    def give(badge_type):
        Badge.objects.get_or_create(user=user, badge_type=badge_type)

    total_sessions = StudySession.objects.filter(user=user).count()
    total_minutes = StudySession.objects.filter(user=user).aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
    resources = Resource.objects.filter(uploaded_by=user).count()
    messages = Message.objects.filter(sender=user).count()
    groups = user.joined_groups.count()
    answers = DoubtAnswer.objects.filter(author=user).count()
    decks = FlashcardDeck.objects.filter(owner=user).count()
    try:
        streak = user.streak.current_streak
    except:
        streak = 0

    if total_sessions >= 10:
        give('marathon')
    if total_minutes >= 500:
        give('marathon')
    if resources >= 3:
        give('resource_hero')
    if messages >= 20:
        give('social_butterfly')
    if streak >= 7:
        give('streak_master')
    if groups >= 2:
        give('group_leader')
    if answers >= 5:
        give('doubt_solver')
    if decks >= 3:
        give('flashcard_king')


# ============ FLASHCARD VIEWS ============
@login_required
def flashcard_home(request):
    my_decks = FlashcardDeck.objects.filter(owner=request.user).order_by('-created_at')
    public_decks = FlashcardDeck.objects.filter(is_public=True).exclude(owner=request.user).order_by('-created_at')[:6]
    return render(request, 'flashcards.html', {
        'my_decks': my_decks,
        'public_decks': public_decks,
    })


@login_required
def flashcard_create_deck(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        subject = request.POST.get('subject', '').strip()
        description = request.POST.get('description', '').strip()
        is_public = request.POST.get('is_public') == 'on'
        if title and subject:
            deck = FlashcardDeck.objects.create(
                owner=request.user, title=title, subject=subject,
                description=description, is_public=is_public
            )
            return redirect('flashcard_deck', deck_id=deck.id)
    return redirect('flashcards')


@login_required
def flashcard_deck(request, deck_id):
    deck = get_object_or_404(FlashcardDeck, id=deck_id)
    if deck.owner != request.user and not deck.is_public:
        return redirect('flashcards')
    cards = deck.cards.all()
    return render(request, 'flashcard_deck.html', {'deck': deck, 'cards': cards})


@login_required
def flashcard_add_card(request, deck_id):
    deck = get_object_or_404(FlashcardDeck, id=deck_id, owner=request.user)
    if request.method == 'POST':
        question = request.POST.get('question', '').strip()
        answer = request.POST.get('answer', '').strip()
        difficulty = request.POST.get('difficulty', 'medium')
        if question and answer:
            Flashcard.objects.create(deck=deck, question=question, answer=answer, difficulty=difficulty)
    return redirect('flashcard_deck', deck_id=deck_id)


@login_required
def flashcard_study(request, deck_id):
    deck = get_object_or_404(FlashcardDeck, id=deck_id)
    if deck.owner != request.user and not deck.is_public:
        return redirect('flashcards')
    cards = list(deck.cards.all())
    return render(request, 'flashcard_study.html', {'deck': deck, 'cards': cards, 'cards_json': [{'id': c.id, 'question': c.question, 'answer': c.answer, 'difficulty': c.difficulty} for c in cards]})


@login_required
def flashcard_delete_deck(request, deck_id):
    deck = get_object_or_404(FlashcardDeck, id=deck_id, owner=request.user)
    deck.delete()
    return redirect('flashcards')


@login_required
def flashcard_delete_card(request, card_id):
    card = get_object_or_404(Flashcard, id=card_id, deck__owner=request.user)
    deck_id = card.deck.id
    card.delete()
    return redirect('flashcard_deck', deck_id=deck_id)


# ============ DOUBT BOARD VIEWS ============
@login_required
def doubt_board(request):
    subject_filter = request.GET.get('subject', '')
    status_filter = request.GET.get('status', '')
    doubts = Doubt.objects.all().order_by('-created_at')
    if subject_filter:
        doubts = doubts.filter(subject__icontains=subject_filter)
    if status_filter == 'solved':
        doubts = doubts.filter(is_solved=True)
    elif status_filter == 'open':
        doubts = doubts.filter(is_solved=False)
    return render(request, 'doubts.html', {'doubts': doubts, 'subject_filter': subject_filter, 'status_filter': status_filter})


@login_required
def doubt_ask(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        body = request.POST.get('body', '').strip()
        subject = request.POST.get('subject', '').strip()
        if title and body and subject:
            doubt = Doubt.objects.create(author=request.user, title=title, body=body, subject=subject)
            return redirect('doubt_detail', doubt_id=doubt.id)
    return render(request, 'doubt_ask.html')


@login_required
def doubt_detail(request, doubt_id):
    doubt = get_object_or_404(Doubt, id=doubt_id)
    answers = doubt.answers.order_by('-is_best', '-created_at')
    return render(request, 'doubt_detail.html', {'doubt': doubt, 'answers': answers})


@login_required
def doubt_answer(request, doubt_id):
    doubt = get_object_or_404(Doubt, id=doubt_id)
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            DoubtAnswer.objects.create(doubt=doubt, author=request.user, content=content)
            award_badges(request.user)
    return redirect('doubt_detail', doubt_id=doubt_id)


@login_required
def doubt_upvote(request, doubt_id):
    doubt = get_object_or_404(Doubt, id=doubt_id)
    if request.user in doubt.upvotes.all():
        doubt.upvotes.remove(request.user)
    else:
        doubt.upvotes.add(request.user)
    return redirect('doubt_detail', doubt_id=doubt_id)


@login_required
def doubt_mark_solved(request, doubt_id):
    doubt = get_object_or_404(Doubt, id=doubt_id, author=request.user)
    doubt.is_solved = True
    doubt.save()
    return redirect('doubt_detail', doubt_id=doubt_id)


@login_required
def answer_mark_best(request, answer_id):
    answer = get_object_or_404(DoubtAnswer, id=answer_id, doubt__author=request.user)
    answer.doubt.answers.update(is_best=False)
    answer.is_best = True
    answer.save()
    answer.doubt.is_solved = True
    answer.doubt.save()
    return redirect('doubt_detail', doubt_id=answer.doubt.id)


@login_required
def answer_upvote(request, answer_id):
    answer = get_object_or_404(DoubtAnswer, id=answer_id)
    if request.user in answer.upvotes.all():
        answer.upvotes.remove(request.user)
    else:
        answer.upvotes.add(request.user)
    return redirect('doubt_detail', doubt_id=answer.doubt.id)


# ============ SYLLABUS TRACKER VIEWS ============
@login_required
def syllabus_home(request):
    syllabi = Syllabus.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'syllabus.html', {'syllabi': syllabi})


@login_required
def syllabus_create(request):
    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        topics_raw = request.POST.get('topics', '').strip()
        if subject:
            syllabus = Syllabus.objects.create(user=request.user, subject=subject)
            if topics_raw:
                for i, topic in enumerate(topics_raw.split('\n')):
                    topic = topic.strip()
                    if topic:
                        SyllabusTopic.objects.create(syllabus=syllabus, name=topic, order=i)
            return redirect('syllabus_detail', syllabus_id=syllabus.id)
    return render(request, 'syllabus_create.html')


@login_required
def syllabus_detail(request, syllabus_id):
    syllabus = get_object_or_404(Syllabus, id=syllabus_id, user=request.user)
    topics = syllabus.topics.all()
    return render(request, 'syllabus_detail.html', {'syllabus': syllabus, 'topics': topics})


@login_required
def syllabus_add_topic(request, syllabus_id):
    syllabus = get_object_or_404(Syllabus, id=syllabus_id, user=request.user)
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            order = syllabus.topics.count()
            SyllabusTopic.objects.create(syllabus=syllabus, name=name, order=order)
    return redirect('syllabus_detail', syllabus_id=syllabus_id)


@login_required
def syllabus_toggle_topic(request, topic_id):
    topic = get_object_or_404(SyllabusTopic, id=topic_id, syllabus__user=request.user)
    topic.is_done = not topic.is_done
    topic.save()
    return redirect('syllabus_detail', syllabus_id=topic.syllabus.id)


@login_required
def syllabus_delete_topic(request, topic_id):
    topic = get_object_or_404(SyllabusTopic, id=topic_id, syllabus__user=request.user)
    syllabus_id = topic.syllabus.id
    topic.delete()
    return redirect('syllabus_detail', syllabus_id=syllabus_id)


@login_required
def syllabus_delete(request, syllabus_id):
    syllabus = get_object_or_404(Syllabus, id=syllabus_id, user=request.user)
    syllabus.delete()
    return redirect('syllabus')


# ============ BADGES VIEW ============
@login_required
def badges_view(request):
    award_badges(request.user)
    earned = Badge.objects.filter(user=request.user)
    earned_types = [b.badge_type for b in earned]
    all_badges = [
        {'type': 'marathon', 'icon': '🏃', 'name': 'Marathon Studier', 'desc': 'Complete 10+ study sessions', 'earned': 'marathon' in earned_types},
        {'type': 'resource_hero', 'icon': '📚', 'name': 'Resource Hero', 'desc': 'Upload 3+ resources', 'earned': 'resource_hero' in earned_types},
        {'type': 'social_butterfly', 'icon': '🦋', 'name': 'Social Butterfly', 'desc': 'Send 20+ messages', 'earned': 'social_butterfly' in earned_types},
        {'type': 'streak_master', 'icon': '🔥', 'name': 'Streak Master', 'desc': 'Maintain a 7-day streak', 'earned': 'streak_master' in earned_types},
        {'type': 'group_leader', 'icon': '👑', 'name': 'Group Leader', 'desc': 'Join 2+ study groups', 'earned': 'group_leader' in earned_types},
        {'type': 'doubt_solver', 'icon': '🧠', 'name': 'Doubt Solver', 'desc': 'Answer 5+ doubts', 'earned': 'doubt_solver' in earned_types},
        {'type': 'flashcard_king', 'icon': '🃏', 'name': 'Flashcard King', 'desc': 'Create 3+ flashcard decks', 'earned': 'flashcard_king' in earned_types},
        {'type': 'night_owl', 'icon': '🦉', 'name': 'Night Owl', 'desc': 'Study time set to Night', 'earned': 'night_owl' in earned_types},
        {'type': 'early_bird', 'icon': '🐦', 'name': 'Early Bird', 'desc': 'Study time set to Morning', 'earned': 'early_bird' in earned_types},
        {'type': 'top_ranker', 'icon': '🏆', 'name': 'Top Ranker', 'desc': 'Reach top 3 on leaderboard', 'earned': 'top_ranker' in earned_types},
    ]
    return render(request, 'badges.html', {'all_badges': all_badges, 'earned_count': len(earned_types)})


# ============ STUDY ROOM VIEWS ============
@login_required
def study_room_home(request):
    active_rooms = StudyRoom.objects.filter(is_active=True).order_by('-started_at')[:10]
    my_rooms = StudyRoom.objects.filter(host=request.user).order_by('-started_at')[:5]
    return render(request, 'study_room.html', {'active_rooms': active_rooms, 'my_rooms': my_rooms})


@login_required
def study_room_create(request):
    if request.method == 'POST':
        duration = int(request.POST.get('duration', 25))
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        room = StudyRoom.objects.create(
            host=request.user, duration_minutes=duration,
            room_code=code, started_at=timezone.now(), is_active=True
        )
        return redirect('study_room_join', room_code=code)
    return redirect('study_room')


@login_required
def study_room_join(request, room_code):
    room = get_object_or_404(StudyRoom, room_code=room_code, is_active=True)
    if room.guest is None and room.host != request.user:
        room.guest = request.user
        room.save()
    return render(request, 'study_room_active.html', {'room': room})


# ============ ASSIGNMENT MANAGER VIEWS ============
@login_required
def assignments_view(request):
    pending = Assignment.objects.filter(user=request.user, is_done=False).order_by('deadline')
    done = Assignment.objects.filter(user=request.user, is_done=True).order_by('-deadline')[:5]
    return render(request, 'assignments.html', {'pending': pending, 'done': done})


@login_required
def assignment_add(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        subject = request.POST.get('subject', '').strip()
        deadline = request.POST.get('deadline', '').strip()
        notes = request.POST.get('notes', '').strip()
        if title and subject and deadline:
            Assignment.objects.create(
                user=request.user, title=title, subject=subject,
                deadline=deadline, notes=notes
            )
    return redirect('assignments')


@login_required
def assignment_done(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id, user=request.user)
    assignment.is_done = True
    assignment.save()
    return redirect('assignments')


@login_required
def assignment_delete(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id, user=request.user)
    assignment.delete()
    return redirect('assignments')