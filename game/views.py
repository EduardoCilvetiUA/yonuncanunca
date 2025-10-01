from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Room, Player


def index(request):
    """Landing page with options to create or join a room."""
    return render(request, 'game/index.html')


def create_room(request):
    """Create a new game room."""
    if request.method == 'POST':
        host_name = request.POST.get('host_name')
        max_lives = int(request.POST.get('max_lives', 5))
        max_rounds = int(request.POST.get('max_rounds', 10))

        if not host_name:
            messages.error(request, 'Debes ingresar tu nombre')
            return render(request, 'game/create_room.html')

        # Validate inputs
        if max_lives < 3 or max_lives > 10:
            messages.error(request, 'Las vidas deben estar entre 3 y 10')
            return render(request, 'game/create_room.html')

        if max_rounds < 5 or max_rounds > 30:
            messages.error(request, 'Las rondas deben estar entre 5 y 30')
            return render(request, 'game/create_room.html')

        # Create room
        room = Room.objects.create(
            host=host_name,
            max_lives=max_lives,
            max_rounds=max_rounds
        )

        # Add host as first player
        Player.objects.create(
            room=room,
            username=host_name,
            lives=max_lives,
            turn_order=0
        )

        # Store username in session
        request.session['username'] = host_name
        request.session['room_code'] = room.code

        return redirect('game:room_lobby', code=room.code)

    return render(request, 'game/create_room.html')


def join_room(request):
    """Join an existing game room."""
    if request.method == 'POST':
        room_code = request.POST.get('room_code', '').upper()
        username = request.POST.get('username')

        if not room_code or not username:
            messages.error(request, 'Debes ingresar el código y tu nombre')
            return render(request, 'game/join_room.html')

        try:
            room = Room.objects.get(code=room_code)

            if room.status != 'waiting':
                messages.error(request, 'El juego ya ha comenzado')
                return render(request, 'game/join_room.html')

            if room.player_set.count() >= 10:
                messages.error(request, 'La sala está llena')
                return render(request, 'game/join_room.html')

            if room.player_set.filter(username=username).exists():
                messages.error(request, 'Este nombre ya está en uso')
                return render(request, 'game/join_room.html')

            # Create player in database
            player_count = room.player_set.count()
            Player.objects.create(
                room=room,
                username=username,
                lives=room.max_lives,
                turn_order=player_count
            )

            # Store username in session
            request.session['username'] = username
            request.session['room_code'] = room_code

            return redirect('game:room_lobby', code=room_code)

        except Room.DoesNotExist:
            messages.error(request, 'Sala no encontrada')
            return render(request, 'game/join_room.html')

    return render(request, 'game/join_room.html')


def room_lobby(request, code):
    """Lobby before game starts where players wait."""
    room = get_object_or_404(Room, code=code)

    if room.status != 'waiting':
        return redirect('game:game_room', code=code)

    username = request.session.get('username')
    if not username:
        return redirect('game:join_room')

    # Check if player exists in room
    try:
        player = room.player_set.get(username=username)
    except Player.DoesNotExist:
        messages.error(request, 'No estás en esta sala')
        return redirect('game:index')

    players = room.player_set.all()
    is_host = room.host == username

    context = {
        'room': room,
        'players': players,
        'username': username,
        'is_host': is_host,
    }

    return render(request, 'game/lobby.html', context)


def game_room(request, code):
    """Active game room."""
    room = get_object_or_404(Room, code=code)

    if room.status == 'waiting':
        return redirect('game:room_lobby', code=code)

    if room.status == 'finished':
        return redirect('game:results', code=code)

    username = request.session.get('username')
    if not username:
        return redirect('game:join_room')

    # Check if player exists in room
    try:
        player = room.player_set.get(username=username)
    except Player.DoesNotExist:
        messages.error(request, 'No estás en esta sala')
        return redirect('game:index')

    # Get all players for initial state
    players = room.player_set.all()

    # Get current question if exists
    from .models import GameQuestion
    current_question = GameQuestion.objects.filter(
        room=room,
        round_number=room.current_round
    ).order_by('-created_at').first()

    # Get current player
    current_player = room.get_current_player()

    context = {
        'room': room,
        'username': username,
        'player': player,
        'players': players,
        'current_question': current_question,
        'current_player': current_player,
    }

    return render(request, 'game/game_room.html', context)


def results(request, code):
    """Game results page."""
    room = get_object_or_404(Room, code=code)

    if room.status != 'finished':
        if room.status == 'waiting':
            return redirect('game:room_lobby', code=code)
        else:
            return redirect('game:game_room', code=code)

    players = room.player_set.all().order_by('-lives', 'username')
    active_players = room.get_active_players()

    winner = None
    if active_players.count() == 1:
        winner = active_players.first()
    elif active_players.count() > 1:
        winner = active_players.order_by('-lives').first()

    context = {
        'room': room,
        'players': players,
        'winner': winner,
    }

    return render(request, 'game/results.html', context)