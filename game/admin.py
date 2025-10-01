from django.contrib import admin
from .models import Room, Player, Question, GameQuestion, Answer


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['code', 'host', 'status', 'current_round', 'max_rounds', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['code', 'host']


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ['username', 'room', 'lives', 'is_ready', 'is_eliminated', 'turn_order']
    list_filter = ['is_ready', 'is_eliminated']
    search_fields = ['username', 'room__code']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'category', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['text']


@admin.register(GameQuestion)
class GameQuestionAdmin(admin.ModelAdmin):
    list_display = ['room', 'player', 'question_text', 'round_number', 'created_at']
    list_filter = ['round_number', 'created_at']
    search_fields = ['question_text', 'room__code']


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['player', 'game_question', 'has_done_it', 'created_at']
    list_filter = ['has_done_it', 'created_at']