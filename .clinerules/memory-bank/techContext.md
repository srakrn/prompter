# Tech Context: Remote Prompter

## Technologies Used

### Backend
- **Python 3.x** - Programming language
- **Flask** - Web framework for HTTP endpoints
- **Flask-SocketIO** - WebSocket support for real-time communication
- **eventlet** / **gevent** - Async workers for SocketIO

### Frontend
- **Vanilla HTML5** - Structure
- **Vanilla CSS3** - Styling (CSS transforms for flip)
- **Vanilla JavaScript** - Client logic and SocketIO client

### Container
- **Docker** - Containerization
- **Dockerfile** - Container image definition
- **docker-compose.yml** - Container orchestration (optional)

## Development Setup

### Prerequisites
- Python 3.8+
- Docker and Docker Compose (optional)
- Web browser (for controller and display)

### Project Structure
```
remote-prompter/
├── app.py              # Flask application with SocketIO
├── templates/
│   ├── controller.html # Controller interface
│   └── display.html    # Display interface
├── static/
│   ├── style.css       # Shared styles
│   └── script.js       # Shared JavaScript
├── Dockerfile          # Container definition
└── requirements.txt    # Python dependencies
```

### Running Locally
```bash
# With Docker
docker build -t remote-prompter .
docker run -p 5000:5000 remote-prompter

# Or directly with Python
pip install -r requirements.txt
python app.py
```

### Accessing the App
- Controller: http://localhost:5000/controller
- Display: http://localhost:5000/display

## Technical Constraints

1. WebSocket connection required between devices
2. Both devices must be on the same network when accessing via IP
3. Server maintains single global state (no multi-session support planned)
4. Mobile browsers should work for display (responsive design)

## Tool Usage Patterns

- **Flask-SocketIO**: Handle WebSocket connections and broadcast events
- **CSS transforms**: Apply flip effects on display (`transform: scaleX(-1)` for horizontal, `scaleY(-1)` for vertical)
- **Scroll sync**: Send scroll position percentage, not pixel values (resolution-independent)
