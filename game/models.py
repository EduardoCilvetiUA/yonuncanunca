from django.db import models
from django.utils import timezone
import random
import string


def generate_room_code():
    """Generate a unique 6-character alphanumeric room code."""
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if not Room.objects.filter(code=code).exists():
            return code


class Room(models.Model):
    STATUS_CHOICES = [
        ('waiting', 'Waiting'),
        ('playing', 'Playing'),
        ('finished', 'Finished'),
    ]

    code = models.CharField(max_length=6, unique=True, default=generate_room_code)
    host = models.CharField(max_length=50)
    max_lives = models.IntegerField(default=5)
    max_rounds = models.IntegerField(default=10)
    current_round = models.IntegerField(default=0)
    current_turn = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Room {self.code} - {self.status}"

    def is_expired(self):
        """Check if room has been active for more than 4 hours."""
        return (timezone.now() - self.created_at).total_seconds() > 14400

    def get_active_players(self):
        """Get players that are not eliminated."""
        return self.player_set.filter(is_eliminated=False)

    def get_current_player(self):
        """Get the player whose turn it is."""
        active_players = self.get_active_players().order_by('turn_order')
        if active_players.exists():
            return active_players[self.current_turn % active_players.count()]
        return None

    def advance_turn(self):
        """Move to the next player's turn."""
        active_count = self.get_active_players().count()
        if active_count > 0:
            self.current_turn = (self.current_turn + 1) % active_count
            if self.current_turn == 0:
                self.current_round += 1
            self.save()


class Player(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    username = models.CharField(max_length=50)
    lives = models.IntegerField()
    is_ready = models.BooleanField(default=False)
    is_eliminated = models.BooleanField(default=False)
    turn_order = models.IntegerField()
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['turn_order']
        unique_together = ['room', 'username']

    def __str__(self):
        return f"{self.username} in Room {self.room.code}"

    def lose_life(self):
        """Reduce player's lives by one and check if eliminated."""
        if self.lives > 0:
            self.lives -= 1
            if self.lives == 0:
                self.is_eliminated = True
            self.save()


class Question(models.Model):
    CATEGORY_CHOICES = [
        ('general', 'General'),
        ('travel', 'Viajes'),
        ('food', 'Comida'),
        ('relationships', 'Relaciones'),
        ('adventures', 'Aventuras'),
        ('embarrassing', 'Vergonzoso'),
    ]

    text = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='general')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.text[:50]} ({self.category})"


class GameQuestion(models.Model):
    """Track questions asked during a specific game."""
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    question_text = models.CharField(max_length=200)
    round_number = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Round {self.round_number}: {self.question_text[:50]}"


class Answer(models.Model):
    """Track individual player answers to questions."""
    game_question = models.ForeignKey(GameQuestion, on_delete=models.CASCADE)
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    has_done_it = models.BooleanField()  # True if player has done it (loses life)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['game_question', 'player']

    def __str__(self):
        return f"{self.player.username}: {'Has hecho' if self.has_done_it else 'Nunca'}"