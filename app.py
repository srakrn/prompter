import os
from functools import wraps

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'remote-prompter-secret'

# Auth config from environment variables
AUTH_USERNAME = os.environ.get('AUTH_USERNAME', '')
AUTH_PASSWORD = os.environ.get('AUTH_PASSWORD', '')

socketio = SocketIO(app, cors_allowed_origins="*")


def require_auth(f):
    """Decorator for HTTP basic auth. If AUTH_USERNAME and AUTH_PASSWORD
    are not set (empty), auth is disabled."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if AUTH_USERNAME and AUTH_PASSWORD:
            auth = request.authorization
            if not auth or auth.username != AUTH_USERNAME or auth.password != AUTH_PASSWORD:
                return ('Unauthorized', 401, {
                    'WWW-Authenticate': 'Basic realm="Remote Prompter"'
                })
        return f(*args, **kwargs)
    return decorated_function


# Characters of text at which scrollSpeed=10 feels "natural".
# Shorter texts get proportionally more speed; longer texts get less.
SCROLL_SPEED_BASE_CHARS = 1000

def compute_speed_factor(user_speed, text):
    """Convert user speed (1-20) into an actual wheel-delta multiplier,
    scaled by text length so the slider feels consistent regardless of
    how much content is loaded."""
    text_len = max(len(text), 50)   # floor at 50 chars to avoid huge numbers
    return round(user_speed * SCROLL_SPEED_BASE_CHARS / text_len, 4)

# Global state - maintains current teleprompter state
current_state = {
    'text': '',
    'scroll': 0,
    'fontSize': 48,
    'color': '#ffffff',
    'flipH': False,
    'flipV': False,
    'bgColor': '#000000',
    'margin': 0,
    'lineHeight': 1.4,
    'lineIndicatorEnabled': False,
    'lineIndicatorHeight': 60,
    'lineIndicatorY': 50,
    'lineIndicatorBgColor': "#242424",
    'lineIndicatorBorderColor': '#ffffff',
    'scrollSpeed': 10,
    'speedFactor': compute_speed_factor(10, ''),
}

@app.route('/')
@require_auth
def index():
    return render_template('controller.html')

@app.route('/controller')
@require_auth
def controller():
    return render_template('controller.html')

@app.route('/display')
@require_auth
def display():
    return render_template('display.html')

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    # Send current state to newly connected client (includes scrollSpeed + speedFactor)
    emit('state_update', current_state)

@socketio.on('text_update')
def handle_text_update(data):
    current_state['text'] = data.get('text', '')
    current_state['speedFactor'] = compute_speed_factor(
        current_state['scrollSpeed'], current_state['text'])
    emit('text_update', {'text': current_state['text']}, broadcast=True)
    # Only the controller needs speedFactor updates; emit to all (display ignores it)
    emit('speed_factor_update', {'speedFactor': current_state['speedFactor']}, broadcast=True)

@socketio.on('scroll_speed_update')
def handle_scroll_speed_update(data):
    current_state['scrollSpeed'] = data.get('scrollSpeed', 10)
    current_state['speedFactor'] = compute_speed_factor(
        current_state['scrollSpeed'], current_state['text'])
    emit('speed_factor_update', {'speedFactor': current_state['speedFactor']}, broadcast=True)

@socketio.on('scroll_update')
def handle_scroll_update(data):
    current_state['scroll'] = data.get('scroll', 0)
    emit('scroll_update', {'scroll': current_state['scroll']}, broadcast=True)

@socketio.on('style_update')
def handle_style_update(data):
    current_state['fontSize'] = data.get('fontSize', current_state['fontSize'])
    current_state['color'] = data.get('color', current_state['color'])
    current_state['flipH'] = data.get('flipH', current_state['flipH'])
    current_state['flipV'] = data.get('flipV', current_state['flipV'])
    current_state['bgColor'] = data.get('bgColor', current_state['bgColor'])
    current_state['margin'] = data.get('margin', current_state['margin'])
    current_state['lineHeight'] = data.get('lineHeight', current_state['lineHeight'])
    current_state['lineIndicatorEnabled'] = data.get('lineIndicatorEnabled', current_state['lineIndicatorEnabled'])
    current_state['lineIndicatorHeight'] = data.get('lineIndicatorHeight', current_state['lineIndicatorHeight'])
    current_state['lineIndicatorY'] = data.get('lineIndicatorY', current_state['lineIndicatorY'])
    current_state['lineIndicatorBgColor'] = data.get('lineIndicatorBgColor', current_state['lineIndicatorBgColor'])
    current_state['lineIndicatorBorderColor'] = data.get('lineIndicatorBorderColor', current_state['lineIndicatorBorderColor'])
    emit('style_update', {
        'fontSize': current_state['fontSize'],
        'color': current_state['color'],
        'flipH': current_state['flipH'],
        'flipV': current_state['flipV'],
        'bgColor': current_state['bgColor'],
        'margin': current_state['margin'],
        'lineHeight': current_state['lineHeight'],
        'lineIndicatorEnabled': current_state['lineIndicatorEnabled'],
        'lineIndicatorHeight': current_state['lineIndicatorHeight'],
        'lineIndicatorY': current_state['lineIndicatorY'],
        'lineIndicatorBgColor': current_state['lineIndicatorBgColor'],
        'lineIndicatorBorderColor': current_state['lineIndicatorBorderColor'],
    }, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)
