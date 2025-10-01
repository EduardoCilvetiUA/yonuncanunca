import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Room, Player, GameQuestion, Answer, Question
import random


class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_code = self.scope['url_route']['kwargs']['room_code']
        self.room_group_name = f'game_{self.room_code}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        event_type = data.get('type')

        if event_type == 'join_room':
            await self.handle_join_room(data)
        elif event_type == 'player_ready':
            await self.handle_player_ready(data)
        elif event_type == 'start_game':
            await self.handle_start_game(data)
        elif event_type == 'submit_question':
            await self.handle_submit_question(data)
        elif event_type == 'submit_answer':
            await self.handle_submit_answer(data)
        elif event_type == 'send_message':
            await self.handle_chat_message(data)
        elif event_type == 'use_random_question':
            await self.handle_random_question(data)

    async def handle_join_room(self, data):
        username = data.get('username')
        result = await self.add_player_to_room(username)

        if result['success']:
            # Broadcast updated player list to everyone in room
            players = await self.get_players_data()
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'player_joined',
                    'players': players,
                    'username': username
                }
            )
        else:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': result['message']
            }))

    async def handle_player_ready(self, data):
        username = data.get('username')
        await self.mark_player_ready(username)

        players = await self.get_players_data()
        all_ready = all(p['is_ready'] for p in players)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'player_status_update',
                'players': players,
                'all_ready': all_ready
            }
        )

    async def handle_start_game(self, data):
        username = data.get('username')
        result = await self.start_game(username)

        if result['success']:
            game_state = await self.get_game_state()
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'game_started',
                    'game_state': game_state
                }
            )
        else:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': result['message']
            }))

    async def handle_submit_question(self, data):
        username = data.get('username')
        question_text = data.get('question')

        result = await self.submit_question(username, question_text)

        if result['success']:
            game_state = await self.get_game_state()
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'question_submitted',
                    'game_state': game_state,
                    'question': question_text
                }
            )
        else:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': result['message']
            }))

    async def handle_submit_answer(self, data):
        username = data.get('username')
        has_done_it = data.get('has_done_it')

        result = await self.submit_answer(username, has_done_it)

        if result['success']:
            # Check if all players have answered
            all_answered = await self.check_all_answered()

            if all_answered:
                # Advance to next turn
                await self.advance_turn()
                game_state = await self.get_game_state()

                # Check if game is finished
                if game_state['status'] == 'finished':
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'game_finished',
                            'game_state': game_state
                        }
                    )
                else:
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'turn_advanced',
                            'game_state': game_state
                        }
                    )
            else:
                # Just update the players' lives
                game_state = await self.get_game_state()
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'answer_recorded',
                        'game_state': game_state,
                        'username': username
                    }
                )

    async def handle_chat_message(self, data):
        username = data.get('username')
        message = data.get('message')

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'username': username,
                'message': message
            }
        )

    async def handle_random_question(self, data):
        username = data.get('username')
        question = await self.get_random_question()

        if question:
            await self.send(text_data=json.dumps({
                'type': 'random_question',
                'question': question
            }))

    # Event handlers for group messages
    async def player_joined(self, event):
        await self.send(text_data=json.dumps({
            'type': 'player_joined',
            'players': event['players'],
            'username': event['username']
        }))

    async def player_status_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'player_status_update',
            'players': event['players'],
            'all_ready': event['all_ready']
        }))

    async def game_started(self, event):
        await self.send(text_data=json.dumps({
            'type': 'game_started',
            'game_state': event['game_state']
        }))

    async def question_submitted(self, event):
        await self.send(text_data=json.dumps({
            'type': 'question_submitted',
            'game_state': event['game_state'],
            'question': event['question']
        }))

    async def answer_recorded(self, event):
        await self.send(text_data=json.dumps({
            'type': 'answer_recorded',
            'game_state': event['game_state'],
            'username': event['username']
        }))

    async def turn_advanced(self, event):
        await self.send(text_data=json.dumps({
            'type': 'turn_advanced',
            'game_state': event['game_state']
        }))

    async def game_finished(self, event):
        await self.send(text_data=json.dumps({
            'type': 'game_finished',
            'game_state': event['game_state']
        }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'username': event['username'],
            'message': event['message']
        }))

    # Database operations
    @database_sync_to_async
    def add_player_to_room(self, username):
        try:
            room = Room.objects.get(code=self.room_code)

            # Check if player already exists (should exist from join_room view)
            if not room.player_set.filter(username=username).exists():
                return {'success': False, 'message': 'Jugador no encontrado en la sala'}

            return {'success': True}
        except Room.DoesNotExist:
            return {'success': False, 'message': 'Sala no encontrada'}

    @database_sync_to_async
    def get_players_data(self):
        room = Room.objects.get(code=self.room_code)
        players = room.player_set.all()
        return [{
            'username': p.username,
            'lives': p.lives,
            'is_ready': p.is_ready,
            'is_eliminated': p.is_eliminated,
            'turn_order': p.turn_order
        } for p in players]

    @database_sync_to_async
    def mark_player_ready(self, username):
        room = Room.objects.get(code=self.room_code)
        player = room.player_set.get(username=username)
        player.is_ready = True
        player.save()

    @database_sync_to_async
    def start_game(self, username):
        try:
            room = Room.objects.get(code=self.room_code)

            if room.host != username:
                return {'success': False, 'message': 'Solo el host puede iniciar el juego'}

            if room.player_set.count() < 2:
                return {'success': False, 'message': 'Se necesitan al menos 2 jugadores'}

            if not all(p.is_ready for p in room.player_set.all()):
                return {'success': False, 'message': 'Todos los jugadores deben estar listos'}

            room.status = 'playing'
            room.current_round = 1
            room.current_turn = 0
            room.save()

            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    @database_sync_to_async
    def submit_question(self, username, question_text):
        try:
            room = Room.objects.get(code=self.room_code)
            player = room.player_set.get(username=username)
            current_player = room.get_current_player()

            if current_player.username != username:
                return {'success': False, 'message': 'No es tu turno'}

            GameQuestion.objects.create(
                room=room,
                player=player,
                question_text=question_text,
                round_number=room.current_round
            )

            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    @database_sync_to_async
    def submit_answer(self, username, has_done_it):
        try:
            room = Room.objects.get(code=self.room_code)
            player = room.player_set.get(username=username)

            # Get the current question
            current_question = GameQuestion.objects.filter(
                room=room,
                round_number=room.current_round
            ).order_by('-created_at').first()

            if not current_question:
                return {'success': False, 'message': 'No hay pregunta actual'}

            # Don't allow the person who asked to answer
            if current_question.player.username == username:
                return {'success': False, 'message': 'No puedes responder tu propia pregunta'}

            # Check if already answered
            if Answer.objects.filter(game_question=current_question, player=player).exists():
                return {'success': False, 'message': 'Ya has respondido'}

            # Record answer
            Answer.objects.create(
                game_question=current_question,
                player=player,
                has_done_it=has_done_it
            )

            # Lose life if has done it
            if has_done_it:
                player.lose_life()

            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    @database_sync_to_async
    def check_all_answered(self):
        room = Room.objects.get(code=self.room_code)
        current_question = GameQuestion.objects.filter(
            room=room,
            round_number=room.current_round
        ).order_by('-created_at').first()

        if not current_question:
            return False

        # Count players who should answer (all except the one who asked)
        active_players = room.get_active_players()
        players_who_should_answer = active_players.exclude(id=current_question.player.id)
        answer_count = Answer.objects.filter(game_question=current_question).count()

        print(f"[DEBUG] Check all answered:")
        print(f"  - Active players: {active_players.count()}")
        print(f"  - Players who should answer: {players_who_should_answer.count()}")
        print(f"  - Answer count: {answer_count}")
        print(f"  - All answered: {answer_count >= players_who_should_answer.count()}")

        return answer_count >= players_who_should_answer.count()

    @database_sync_to_async
    def advance_turn(self):
        room = Room.objects.get(code=self.room_code)

        # Check if only one player left
        active_players = room.get_active_players()
        active_count = active_players.count()

        if active_count <= 1:
            room.status = 'finished'
            room.save()
            return

        # Advance turn
        old_turn = room.current_turn
        room.current_turn = (room.current_turn + 1) % active_count

        # If we wrapped around to 0, we completed a round
        if room.current_turn == 0 or room.current_turn < old_turn:
            room.current_round += 1

        # Check if max rounds reached
        if room.current_round > room.max_rounds:
            room.status = 'finished'

        room.save()

    @database_sync_to_async
    def get_game_state(self):
        room = Room.objects.get(code=self.room_code)
        players = room.player_set.all()

        current_player = room.get_current_player()

        # Get the most recent question for this round
        latest_question = GameQuestion.objects.filter(
            room=room,
            round_number=room.current_round
        ).order_by('-created_at').first()

        # Check if this question has been fully answered
        current_question = None
        answered_usernames = []

        if latest_question:
            active_players = room.get_active_players()
            players_who_should_answer = active_players.exclude(id=latest_question.player.id)
            answer_count = Answer.objects.filter(game_question=latest_question).count()

            # Only show question if not everyone has answered yet
            if answer_count < players_who_should_answer.count():
                current_question = latest_question
                answered_usernames = list(
                    Answer.objects.filter(game_question=latest_question)
                    .values_list('player__username', flat=True)
                )

        # Determine winner if game is finished
        winner = None
        if room.status == 'finished':
            active = room.get_active_players()
            if active.count() == 1:
                winner = active.first().username
            elif active.count() > 1:
                # Most lives wins
                winner = active.order_by('-lives').first().username

        return {
            'status': room.status,
            'current_round': room.current_round,
            'max_rounds': room.max_rounds,
            'current_player': current_player.username if current_player else None,
            'current_question': current_question.question_text if current_question else None,
            'question_asker': current_question.player.username if current_question else None,
            'answered_usernames': answered_usernames,
            'players': [{
                'username': p.username,
                'lives': p.lives,
                'is_eliminated': p.is_eliminated,
                'turn_order': p.turn_order
            } for p in players],
            'winner': winner
        }

    @database_sync_to_async
    def get_random_question(self):
        questions = list(Question.objects.filter(is_active=True).values_list('text', flat=True))
        if questions:
            return random.choice(questions)
        return None