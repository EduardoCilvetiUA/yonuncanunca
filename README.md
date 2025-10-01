# 🎉 Yo Nunca Nunca - Juego Multijugador Online

Aplicación web del clásico juego "Yo Nunca Nunca" (Never Have I Ever) construida con Django y WebSockets para partidas en tiempo real.

## 🎮 Características

- **Multijugador en tiempo real**: 2-10 jugadores por sala usando WebSockets
- **Salas personalizables**: Configura vidas (3-10) y rondas (5-30)
- **Sistema de turnos**: Rotación automática entre jugadores
- **Chat en vivo**: Comunícate con otros jugadores durante la partida
- **Banco de preguntas**: 50 preguntas predefinidas disponibles
- **Interfaz responsive**: Diseñada con Bootstrap 5
- **Sin autenticación**: Solo requiere nombre de usuario temporal

## 🚀 Inicio Rápido con Docker (Recomendado)

### Prerrequisitos

- Docker
- Docker Compose

### Instalación

1. **Clonar o descargar el proyecto**

2. **Ejecutar con Docker Compose**

```bash
docker-compose up --build
```

3. **Acceder a la aplicación**

Abre tu navegador en: `http://localhost:8000`

¡Eso es todo! Docker configurará automáticamente:
- La aplicación Django con Channels
- Redis para WebSockets
- Base de datos SQLite
- 50 preguntas predefinidas

### Comandos Docker útiles

```bash
# Detener los contenedores
docker-compose down

# Ver logs
docker-compose logs -f

# Reiniciar servicios
docker-compose restart

# Eliminar todo (incluyendo volúmenes)
docker-compose down -v
```

## 🔧 Instalación Manual (Sin Docker)

### Prerrequisitos

- Python 3.10+
- Redis Server

### Pasos

1. **Crear entorno virtual**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

2. **Instalar dependencias**

```bash
pip install -r requirements.txt
```

3. **Iniciar Redis**

```bash
# Windows (descargar desde https://redis.io/download/)
redis-server

# Linux/Mac
redis-server
```

4. **Ejecutar migraciones**

```bash
python manage.py migrate
```

5. **Cargar preguntas predefinidas**

```bash
python manage.py loaddata game/fixtures/questions.json
```

6. **Iniciar servidor**

```bash
daphne -b 0.0.0.0 -p 8000 yo_nunca.asgi:application
```

O para desarrollo:

```bash
python manage.py runserver
```

7. **Acceder a la aplicación**

Abre tu navegador en: `http://localhost:8000`

## 📖 Cómo Jugar

### Crear una Sala

1. En la página principal, haz clic en "Crear Sala"
2. Ingresa tu nombre
3. Configura:
   - **Vidas por jugador**: 3-10 (recomendado: 5)
   - **Número de rondas**: 5-30 (recomendado: 10)
4. Se generará un código único de 6 caracteres
5. Comparte este código con tus amigos

### Unirse a una Sala

1. Haz clic en "Unirse a Sala"
2. Ingresa el código de 6 caracteres
3. Ingresa tu nombre
4. Espera en el lobby hasta que todos estén listos

### Durante el Juego

1. **Espera tu turno**: Un jugador diferente tiene el turno cada vez
2. **En tu turno**:
   - Escribe una afirmación "Yo nunca..."
   - O usa el botón "Pregunta Aleatoria" para obtener una sugerencia
3. **Cuando otro juega**:
   - Lee la afirmación
   - Haz clic en "Lo he hecho" si lo has hecho (pierdes 1 vida)
   - Haz clic en "Nunca lo he hecho" si no lo has hecho (mantienes tus vidas)
4. **Eliminación**: Cuando tus vidas llegan a 0, quedas eliminado
5. **Victoria**:
   - Último jugador con vidas
   - O jugador con más vidas al terminar las rondas

## 🏗️ Estructura del Proyecto

```
Proyecto/
├── yo_nunca/              # Configuración Django
│   ├── settings.py        # Configuración principal
│   ├── asgi.py           # Configuración ASGI/WebSockets
│   └── urls.py           # URLs principales
├── game/                  # App principal del juego
│   ├── models.py         # Modelos: Room, Player, Question, etc.
│   ├── views.py          # Vistas Django
│   ├── consumers.py      # Consumidores WebSocket
│   ├── routing.py        # Rutas WebSocket
│   ├── urls.py           # URLs de la app
│   ├── templates/        # Templates HTML
│   └── fixtures/         # Datos iniciales (preguntas)
├── docker-compose.yml    # Configuración Docker Compose
├── Dockerfile           # Imagen Docker
├── requirements.txt     # Dependencias Python
└── manage.py           # CLI Django
```

## 🔌 API WebSocket

La aplicación usa WebSockets para comunicación en tiempo real. Los eventos principales son:

### Eventos del Cliente → Servidor

```javascript
// Unirse a sala
{type: 'join_room', username: 'nombre'}

// Marcar listo
{type: 'player_ready', username: 'nombre'}

// Iniciar juego (solo host)
{type: 'start_game', username: 'nombre'}

// Enviar pregunta
{type: 'submit_question', username: 'nombre', question: 'texto'}

// Responder pregunta
{type: 'submit_answer', username: 'nombre', has_done_it: true/false}

// Enviar mensaje de chat
{type: 'send_message', username: 'nombre', message: 'texto'}

// Obtener pregunta aleatoria
{type: 'use_random_question', username: 'nombre'}
```

### Eventos del Servidor → Cliente

```javascript
// Jugador se unió
{type: 'player_joined', players: [...], username: 'nombre'}

// Actualización de estado
{type: 'player_status_update', players: [...], all_ready: boolean}

// Juego iniciado
{type: 'game_started', game_state: {...}}

// Pregunta enviada
{type: 'question_submitted', game_state: {...}, question: 'texto'}

// Respuesta registrada
{type: 'answer_recorded', game_state: {...}, username: 'nombre'}

// Turno avanzado
{type: 'turn_advanced', game_state: {...}}

// Juego terminado
{type: 'game_finished', game_state: {...}}

// Mensaje de chat
{type: 'chat_message', username: 'nombre', message: 'texto'}

// Error
{type: 'error', message: 'descripción'}
```

## 🛠️ Tecnologías Utilizadas

- **Backend**: Django 4.2
- **WebSockets**: Django Channels 4.0
- **Channel Layer**: Redis (channels-redis)
- **Frontend**: Bootstrap 5 + JavaScript vanilla
- **Base de Datos**: SQLite (desarrollo) / PostgreSQL (producción recomendada)
- **Servidor ASGI**: Daphne
- **Containerización**: Docker + Docker Compose

## ⚙️ Configuración Avanzada

### Variables de Entorno

Puedes configurar las siguientes variables en Docker:

```yaml
environment:
  - REDIS_HOST=redis
  - REDIS_PORT=6379
  - DEBUG=True
```

### Usar PostgreSQL en Producción

1. Actualiza `requirements.txt`:
```
psycopg2-binary==2.9.9
```

2. Modifica `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'yo_nunca'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

3. Actualiza `docker-compose.yml` para incluir PostgreSQL

### Añadir Preguntas Personalizadas

1. Accede al panel de administración:
```bash
python manage.py createsuperuser
```

2. Visita: `http://localhost:8000/admin`

3. Añade preguntas en la sección "Questions"

O edita directamente `game/fixtures/questions.json`

## 📊 Panel de Administración

El proyecto incluye Django Admin para gestionar:
- Salas activas
- Jugadores
- Preguntas del banco
- Historial de partidas

Acceso: `http://localhost:8000/admin`

## 🔒 Seguridad

**⚠️ IMPORTANTE para Producción:**

1. **Cambiar SECRET_KEY** en `settings.py`
2. **Establecer DEBUG = False**
3. **Configurar ALLOWED_HOSTS** apropiadamente
4. **Usar HTTPS** para conexiones WebSocket seguras (wss://)
5. **Configurar CSRF_TRUSTED_ORIGINS**
6. **Usar base de datos PostgreSQL**

## 🐛 Solución de Problemas

### WebSocket no conecta

- Verifica que Redis esté corriendo: `docker-compose logs redis`
- Comprueba que el puerto 6379 esté disponible
- En producción, asegúrate de usar `wss://` en lugar de `ws://`

### Error de migraciones

```bash
docker-compose exec web python manage.py migrate --run-syncdb
```

### Limpiar base de datos

```bash
docker-compose down -v
docker-compose up --build
```

### Ver logs en tiempo real

```bash
docker-compose logs -f web
```

## 📝 Licencia

Este proyecto es de código abierto para propósitos educativos.

## 👥 Contribuir

Las contribuciones son bienvenidas:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 🎯 Roadmap

- [ ] Sistema de puntuación
- [ ] Estadísticas de jugadores
- [ ] Temas/categorías de preguntas
- [ ] Modo de juego competitivo
- [ ] Integración con redes sociales
- [ ] Soporte para múltiples idiomas
- [ ] Progressive Web App (PWA)

## 📧 Contacto

Para preguntas o sugerencias, abre un issue en el repositorio.

## 🙏 Agradecimientos

- Bootstrap por la interfaz
- Django Channels por WebSockets
- Comunidad de Django

---

¡Disfruta jugando Yo Nunca Nunca! 🎉🎲