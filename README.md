# Memory Game Browser Interface

A web-based interface for playing a memory matching game, built with Flask and vanilla JavaScript.

## Features

- **Multiple Grid Sizes**: Choose from 2x2 to 10x10 grids
- **AI Players**: Play against different AI difficulty levels:
  - AI Random: Makes random moves
  - AI Memory: Remembers previously seen cards
  - AI Champion: Advanced memory strategies
  - AI Gemini: Smart AI player
- **Beautiful UI**: Modern gradient design with smooth animations
- **Real-time Updates**: Dynamic game state updates
- **Score Tracking**: Keep track of each player's matched pairs

## Project Structure

```
memory_game_browser/
├── main.py                 # Flask application with API endpoints
├── mcp_client.py          # MCP client wrapper
├── memory_game_logic.py   # Core game logic
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Main game interface
└── static/
    ├── style.css          # Styling
    └── game.js            # Frontend game logic
```

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the Flask server:
```bash
python main.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

## How to Play

1. **Setup**: Configure your game
   - Choose grid size (rows and columns)
   - Enter player name
   - Select player type (Human or AI)

2. **Gameplay**:
   - Click "Start New Game" to begin
   - Click cards to flip them
   - Find matching pairs
   - The player with the most pairs wins!

3. **AI Players**:
   - When it's an AI's turn, they will automatically make moves
   - Watch as they try to match cards based on their strategy

## API Endpoints

- `GET /` - Main game interface
- `POST /api/game/create` - Create a new game
- `GET /api/game/<game_id>/state` - Get current game state
- `POST /api/game/<game_id>/flip` - Flip a card
- `POST /api/game/<game_id>/check` - Check if cards match
- `POST /api/game/<game_id>/reset` - Reset flipped cards
- `POST /api/game/<game_id>/next` - Move to next player
- `GET /api/game/<game_id>/ai-guess` - Get AI player's guess

## MCP Integration

This application is designed to work with the MCP (Model Context Protocol) memory-game server. Currently, it uses a local implementation for game logic, but can be configured to use an external MCP server by setting `use_mcp_bridge=True` in the `MCPClient` initialization.

### To configure MCP server integration:

1. In `main.py`, modify the MCPClient initialization:
```python
mcp = MCPClient(use_mcp_bridge=True)
```

2. Implement the `_call_mcp_tool` method in `mcp_client.py` to connect to your MCP server endpoint.

## Technologies Used

- **Backend**: Flask, Python 3
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Game Logic**: Pure Python with emoji cards 🎮🎲🎯

## License

MIT License

