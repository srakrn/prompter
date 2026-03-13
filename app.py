import os
from functools import wraps
import json

from flask import Flask, render_template, request, redirect, jsonify
from flask_socketio import SocketIO, emit, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'remote-prompter-secret'

# Auth config from environment variables
AUTH_USERNAME = os.environ.get('AUTH_USERNAME', '')
AUTH_PASSWORD = os.environ.get('AUTH_PASSWORD', '')

socketio = SocketIO(app, cors_allowed_origins="*")

# In-memory scripts storage
scripts_file = 'scripts.json'

def load_scripts():
    """Load scripts from file."""
    try:
        with open(scripts_file, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_scripts(scripts):
    """Save scripts to file."""
    with open(scripts_file, 'w') as f:
        json.dump(scripts, f, indent=2)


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
    'selectedScriptId': None,
}


def get_script_by_id(script_id):
    """Find a script by ID."""
    scripts = load_scripts()
    for script in scripts:
        if script.get('id') == script_id:
            return script
    return None


def get_next_script_id():
    """Get the next available script ID."""
    scripts = load_scripts()
    if not scripts:
        return 1
    return max(s.get('id', 0) for s in scripts) + 1

@app.route('/')
@require_auth
def index():
    return redirect("/controller")

@app.route('/controller')
@require_auth
def controller():
    return render_template('controller.html')

@app.route('/display')
@require_auth
def display():
    return render_template('display.html')

@app.route('/scripts')
@require_auth
def scripts():
    """Show script management UI."""
    scripts_list = load_scripts()
    return render_template('scripts.html', scripts=scripts_list)

# ─── Scripts API ─────────────────────────────────────────────────────────

@app.route('/api/scripts', methods=['GET'])
@require_auth
def api_get_scripts():
    """Get all scripts."""
    return jsonify(load_scripts())

@app.route('/api/scripts', methods=['POST'])
@require_auth
def api_create_script():
    """Create a new script."""
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'Script name is required'}), 400
    
    scripts = load_scripts()
    new_script = {
        'id': get_next_script_id(),
        'name': data.get('name', ''),
        'script': data.get('script', ''),
    }
    scripts.append(new_script)
    save_scripts(scripts)
    return jsonify(new_script), 201

@app.route('/api/scripts/<int:script_id>', methods=['GET'])
@require_auth
def api_get_script(script_id):
    """Get a single script by ID."""
    script = get_script_by_id(script_id)
    if not script:
        return jsonify({'error': 'Script not found'}), 404
    return jsonify(script)

@app.route('/api/scripts/<int:script_id>', methods=['PUT'])
@require_auth
def api_update_script(script_id):
    """Update an existing script."""
    data = request.get_json()
    scripts = load_scripts()
    
    for script in scripts:
        if script.get('id') == script_id:
            if data.get('name') is not None:
                script['name'] = data['name']
            if data.get('script') is not None:
                script['script'] = data['script']
            save_scripts(scripts)
            return jsonify(script)
    
    return jsonify({'error': 'Script not found'}), 404

@app.route('/api/scripts/<int:script_id>', methods=['DELETE'])
@require_auth
def api_delete_script(script_id):
    """Delete a script."""
    scripts = load_scripts()
    initial_len = len(scripts)
    scripts = [s for s in scripts if s.get('id') != script_id]
    
    if len(scripts) == initial_len:
        return jsonify({'error': 'Script not found'}), 404
    
    save_scripts(scripts)
    
    # If deleted script was selected, clear selection
    if current_state.get('selectedScriptId') == script_id:
        current_state['selectedScriptId'] = None
        current_state['text'] = ''
        # Broadcast the cleared text to all clients
        emit('text_update', {'text': ''}, broadcast=True)
    
    return jsonify({'success': True})

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    # Send current state to newly connected client (includes scrollSpeed + speedFactor)
    # Include selected script info
    state = dict(current_state)
    if current_state.get('selectedScriptId'):
        script = get_script_by_id(current_state['selectedScriptId'])
        if script:
            state['selectedScriptName'] = script.get('name', '')
        else:
            state['selectedScriptId'] = None
            state['selectedScriptName'] = ''
    else:
        state['selectedScriptName'] = ''
    emit('state_update', state)

@socketio.on('select_script')
def handle_select_script(data):
    """Handle script selection from controller."""
    script_id = data.get('scriptId')
    if script_id is None:
        # Deselect - clear text
        current_state['selectedScriptId'] = None
        current_state['text'] = ''
        current_state['speedFactor'] = compute_speed_factor(
            current_state['scrollSpeed'], '')
        emit('text_update', {'text': ''}, broadcast=True)
        emit('selected_script_update', {
            'scriptId': None,
            'scriptName': '',
        }, broadcast=True)
    else:
        script = get_script_by_id(script_id)
        if script:
            current_state['selectedScriptId'] = script_id
            current_state['text'] = script.get('script', '')
            current_state['speedFactor'] = compute_speed_factor(
                current_state['scrollSpeed'], current_state['text'])
            emit('text_update', {'text': current_state['text']}, broadcast=True)
            emit('speed_factor_update', {'speedFactor': current_state['speedFactor']}, broadcast=True)
            emit('selected_script_update', {
                'scriptId': script_id,
                'scriptName': script.get('name', ''),
            }, broadcast=True)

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
