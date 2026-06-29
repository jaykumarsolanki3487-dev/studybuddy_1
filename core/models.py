from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    college = models.CharField(max_length=200)
    semester = models.IntegerField(default=1)
    courses = models.CharField(max_length=500)
    strengths = models.CharField(max_length=300)
    study_time = models.CharField(max_length=50, choices=[
        ('morning', 'Morning'),
        ('night', 'Night'),
        ('anytime', 'Anytime'),
    ])
    availability = models.CharField(max_length=200)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(blank=True, max_length=300)

    def __str__(self):
        return self.user.username


class Resource(models.Model):
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='resources/')
    subject = models.CharField(max_length=100)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.sender} to {self.receiver}: {self.content[:30]}"


class StudyGroup(models.Model):
    GROUP_TYPE = [
        ('open', 'Open — Anyone can join'),
        ('private', 'Private — Invite only'),
    ]
    name = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    rules = models.TextField(blank=True)
    group_type = models.CharField(max_length=10, choices=GROUP_TYPE, default='open')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    members = models.ManyToManyField(User, related_name='joined_groups', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def member_count(self):
        return self.members.count()


class GroupMessage(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender} in {self.group}: {self.content[:30]}"


class GroupResource(models.Model):
    group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE, related_name='resources')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='group_resources/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class StudySession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_sessions')
    duration_minutes = models.IntegerField(default=25)
    date = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.duration_minutes} min on {self.date}"


class StudyStreak(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='streak')
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_active = models.DateField(null=True, blank=True)
    total_days = models.IntegerField(default=0)

    def update_streak(self):
        today = date.today()
        if self.last_active == today:
            return
        if self.last_active and (today - self.last_active).days == 1:
            self.current_streak += 1
        else:
            self.current_streak = 1
        self.total_days += 1
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak
        self.last_active = today
        self.save()

    def __str__(self):
        return f"{self.user.username} - {self.current_streak} day streak"

# ============ FLASHCARDS ============
class FlashcardDeck(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='decks')
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def card_count(self):
        return self.cards.count()


class Flashcard(models.Model):
    deck = models.ForeignKey(FlashcardDeck, on_delete=models.CASCADE, related_name='cards')
    question = models.TextField()
    answer = models.TextField()
    difficulty = models.CharField(max_length=10, choices=[
        ('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')
    ], default='medium')
    next_review = models.DateField(default=date.today)
    review_count = models.IntegerField(default=0)

    def __str__(self):
        return self.question[:50]


# ============ DOUBT BOARD ============
class Doubt(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doubts')
    title = models.CharField(max_length=300)
    body = models.TextField()
    subject = models.CharField(max_length=100)
    is_solved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    upvotes = models.ManyToManyField(User, related_name='upvoted_doubts', blank=True)

    def __str__(self):
        return self.title

    def upvote_count(self):
        return self.upvotes.count()


class DoubtAnswer(models.Model):
    doubt = models.ForeignKey(Doubt, on_delete=models.CASCADE, related_name='answers')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answers')
    content = models.TextField()
    is_best = models.BooleanField(default=False)
    upvotes = models.ManyToManyField(User, related_name='upvoted_answers', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def upvote_count(self):
        return self.upvotes.count()

    def __str__(self):
        return f"Answer by {self.author} on {self.doubt}"


# ============ SYLLABUS TRACKER ============
class Syllabus(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='syllabi')
    subject = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.subject}"

    def completion_percent(self):
        total = self.topics.count()
        if total == 0:
            return 0
        done = self.topics.filter(is_done=True).count()
        return round((done / total) * 100)


class SyllabusTopic(models.Model):
    syllabus = models.ForeignKey(Syllabus, on_delete=models.CASCADE, related_name='topics')
    name = models.CharField(max_length=200)
    is_done = models.BooleanField(default=False)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


# ============ BADGES ============
class Badge(models.Model):
    BADGE_TYPES = [
        ('night_owl', '🦉 Night Owl'),
        ('marathon', '🏃 Marathon Studier'),
        ('resource_hero', '📚 Resource Hero'),
        ('social_butterfly', '🦋 Social Butterfly'),
        ('streak_master', '🔥 Streak Master'),
        ('group_leader', '👑 Group Leader'),
        ('doubt_solver', '🧠 Doubt Solver'),
        ('early_bird', '🐦 Early Bird'),
        ('flashcard_king', '🃏 Flashcard King'),
        ('top_ranker', '🏆 Top Ranker'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
    badge_type = models.CharField(max_length=30, choices=BADGE_TYPES)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'badge_type']

    def __str__(self):
        return f"{self.user.username} - {self.badge_type}"


# ============ STUDY ROOM ============
class StudyRoom(models.Model):
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_rooms')
    guest = models.ForeignKey(User, on_delete=models.CASCADE, related_name='joined_rooms', null=True, blank=True)
    duration_minutes = models.IntegerField(default=25)
    started_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    room_code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return f"Room {self.room_code} by {self.host.username}"


# ============ ASSIGNMENT MANAGER ============
class Assignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    deadline = models.DateTimeField()
    is_done = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['deadline']

    def __str__(self):
        return self.title   