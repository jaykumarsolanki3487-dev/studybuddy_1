from django.contrib import admin
from django.urls import path
from core import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home_view, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('buddies/', views.find_buddies, name='buddies'),
    path('resources/', views.resources_view, name='resources'),
    path('resources/delete/<int:resource_id>/', views.delete_resource, name='delete_resource'),
    path('pomodoro/', views.pomodoro_view, name='pomodoro'),
    path('log-session/', views.log_session, name='log_session'),
    path('chat/<int:receiver_id>/', views.chat_view, name='chat'),
    path('search/', views.search_view, name='search'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('groups/', views.group_list, name='group_list'),
    path('groups/create/', views.group_create, name='group_create'),
    path('groups/<int:group_id>/', views.group_detail, name='group_detail'),
    path('groups/<int:group_id>/join/', views.group_join, name='group_join'),
    path('groups/<int:group_id>/leave/', views.group_leave, name='group_leave'),
    path('groups/<int:group_id>/delete/', views.group_delete, name='group_delete'),
    path('groups/<int:group_id>/video/', views.group_video, name='group_video'),

    # Flashcards
    path('flashcards/', views.flashcard_home, name='flashcards'),
    path('flashcards/create/', views.flashcard_create_deck, name='flashcard_create'),
    path('flashcards/<int:deck_id>/', views.flashcard_deck, name='flashcard_deck'),
    path('flashcards/<int:deck_id>/add/', views.flashcard_add_card, name='flashcard_add'),
    path('flashcards/<int:deck_id>/study/', views.flashcard_study, name='flashcard_study'),
    path('flashcards/<int:deck_id>/delete/', views.flashcard_delete_deck, name='flashcard_delete'),
    path('flashcards/card/<int:card_id>/delete/', views.flashcard_delete_card, name='flashcard_delete_card'),

    # Doubt Board
    path('doubts/', views.doubt_board, name='doubts'),
    path('doubts/ask/', views.doubt_ask, name='doubt_ask'),
    path('doubts/<int:doubt_id>/', views.doubt_detail, name='doubt_detail'),
    path('doubts/<int:doubt_id>/answer/', views.doubt_answer, name='doubt_answer'),
    path('doubts/<int:doubt_id>/upvote/', views.doubt_upvote, name='doubt_upvote'),
    path('doubts/<int:doubt_id>/solve/', views.doubt_mark_solved, name='doubt_solve'),
    path('answers/<int:answer_id>/best/', views.answer_mark_best, name='answer_best'),
    path('answers/<int:answer_id>/upvote/', views.answer_upvote, name='answer_upvote'),

    # Syllabus Tracker
    path('syllabus/', views.syllabus_home, name='syllabus'),
    path('syllabus/create/', views.syllabus_create, name='syllabus_create'),
    path('syllabus/<int:syllabus_id>/', views.syllabus_detail, name='syllabus_detail'),
    path('syllabus/<int:syllabus_id>/add-topic/', views.syllabus_add_topic, name='syllabus_add_topic'),
    path('syllabus/topic/<int:topic_id>/toggle/', views.syllabus_toggle_topic, name='syllabus_toggle'),
    path('syllabus/topic/<int:topic_id>/delete/', views.syllabus_delete_topic, name='syllabus_delete_topic'),
    path('syllabus/<int:syllabus_id>/delete/', views.syllabus_delete, name='syllabus_delete'),

    # Badges
    path('badges/', views.badges_view, name='badges'),

    # Study Room
    path('study-room/', views.study_room_home, name='study_room'),
    path('study-room/create/', views.study_room_create, name='study_room_create'),
    path('study-room/<str:room_code>/', views.study_room_join, name='study_room_join'),

    # Assignments
    path('assignments/', views.assignments_view, name='assignments'),
    path('assignments/add/', views.assignment_add, name='assignment_add'),
    path('assignments/<int:assignment_id>/done/', views.assignment_done, name='assignment_done'),
    path('assignments/<int:assignment_id>/delete/', views.assignment_delete, name='assignment_delete'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)