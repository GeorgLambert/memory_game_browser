from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import os
import sys

app = Flask(__name__)
CORS(app)

# Store active game ID in memory (for simplicity)
current_game_id = None

# Import MCP client wrapper
from mcp_client import MCPClient

mcp = MCPClient()


@app.route('/')
def index():
    """Render the main game page"""
    return render_template('index.html')


@app.route('/api/games', methods=['GET'])
def list_games():
    """List all active games"""
    try:
        result = mcp.list_games()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e), "games": [], "total_games": 0}), 500


@app.route('/api/game/create', methods=['POST'])
def create_game():
    """Create a new memory game"""
    global current_game_id
    data = request.json

    rows = data.get('rows', 4)
    cols = data.get('cols', 4)
    player_names = data.get('player_names', ['Player 1'])
    player_types = data.get('player_types', ['Human'])
    player_colors = data.get('player_colors', ['blue'])

    try:
        result = mcp.create_game(rows, cols, player_names, player_types, player_colors)
        if 'game_id' in result:
            current_game_id = result['game_id']
            return jsonify({
                "success": True,
                "game_id": result['game_id'],
                "message": result.get('message', 'Game created successfully')
            })
        else:
            return jsonify({
                "success": False,
                "message": result.get('error', 'Failed to create game')
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@app.route('/api/game/<game_id>/state', methods=['GET'])
def get_game_state(game_id):
    """Get the current state of a game"""
    try:
        result = mcp.get_game_state(game_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/game/<game_id>/flip', methods=['POST'])
def flip_card(game_id):
    """Flip a card at the specified position"""
    data = request.json
    row = data.get('row')
    col = data.get('col')

    try:
        result = mcp.flip_card(game_id, row, col)
        return jsonify({
            "success": True,
            "message": result.get('message', 'Card flipped')
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@app.route('/api/game/<game_id>/check', methods=['POST'])
def check_match(game_id):
    """Check if two flipped cards match"""
    try:
        result = mcp.check_match(game_id)
        return jsonify({
            "success": True,
            "matched": result.get('matched', False),
            "message": result.get('message', '')
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@app.route('/api/game/<game_id>/reset', methods=['POST'])
def reset_flipped(game_id):
    """Reset/hide the currently flipped cards"""
    try:
        result = mcp.reset_flipped(game_id)
        return jsonify({
            "success": True,
            "message": result.get('message', 'Cards reset')
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@app.route('/api/game/<game_id>/next', methods=['POST'])
def next_player(game_id):
    """Move to the next player's turn"""
    try:
        result = mcp.next_player(game_id)
        return jsonify({
            "success": True,
            "message": result.get('message', 'Next player')
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


@app.route('/api/game/<game_id>/ai-guess', methods=['GET'])
def ai_guess(game_id):
    """Get an AI player's guess"""
    try:
        result = mcp.ai_guess(game_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e), "row": 0, "col": 0}), 500


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)

    app.run(debug=True, host='0.0.0.0', port=5000)
