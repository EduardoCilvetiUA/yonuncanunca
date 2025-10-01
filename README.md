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

