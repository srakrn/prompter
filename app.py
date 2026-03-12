from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, send

app = Flask(__name__)
app.config['SECRET_KEY'] = 'remote-prompter-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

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
}

@app.route('/')
def index():
    return render_template('controller.html')

@app.route('/controller')
def controller():
    return render_template('controller.html')

@app.route('/display')
def display():
    return render_template('display.html')

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    # Send current state to newly connected client
    emit('state_update', current_state)

@socketio.on('text_update')
def handle_text_update(data):
    current_state['text'] = data.get('text', '')
    emit('text_update', {'text': current_state['text']}, broadcast=True)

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
