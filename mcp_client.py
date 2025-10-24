"""
MCP Client wrapper for Memory Game
This module provides a Python interface to the MCP memory-game server

NOTE: This is a standalone client that communicates with the MCP server.
The actual MCP communication happens through the Claude Desktop app's MCP integration.
This client makes HTTP requests to a bridge server or uses direct MCP protocol calls.

For now, this is a mock implementation. To integrate with the actual MCP server,
you would need to:
1. Use the MCP SDK (e.g., mcp Python package)
2. Connect to the MCP server endpoint
3. Make tool calls through the MCP protocol

Example with MCP SDK:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            result = await session.call_tool("mcp_memory-game_create_game", {...})
"""

import json
import subprocess
from typing import Dict, List, Any, Optional


class MCPClient:
    """Client for interacting with the MCP memory-game server"""

    def __init__(self, use_mcp_bridge=False):
        """
        Initialize the MCP client

        Args:
            use_mcp_bridge: If True, use MCP bridge server. If False, use mock data.
        """
        self.use_mcp_bridge = use_mcp_bridge

    def list_games(self) -> Dict[str, Any]:
        """List all active games"""
        if self.use_mcp_bridge:
            # Call MCP server through bridge
            return self._call_mcp_tool("list_games", {})
        else:
            # Mock implementation
            return {"games": [], "total_games": 0}

    def create_game(self, rows: int, cols: int, player_names: List[str],
                   player_types: Optional[List[str]] = None,
                   player_colors: Optional[List[str]] = None) -> Dict[str, Any]:
        """Create a new memory game"""
        if player_types is None:
            player_types = ['Human'] * len(player_names)
        if player_colors is None:
            player_colors = ['blue', 'purple', 'green'][:len(player_names)]

        # Validate inputs
        if rows < 2 or rows > 10:
            raise ValueError("Rows must be between 2 and 10")
        if cols < 2 or cols > 10:
            raise ValueError("Columns must be between 2 and 10")
        if (rows * cols) % 2 != 0:
            raise ValueError("Total number of cards must be even")
        if len(player_names) != len(player_types):
            raise ValueError("Number of player names must match number of player types")
        if len(player_names) != len(player_colors):
            raise ValueError("Number of player names must match number of player colors")

        if self.use_mcp_bridge:
            return self._call_mcp_tool("create_game", {
                "rows": rows,
                "cols": cols,
                "player_names": player_names,
                "player_types": player_types,
                "player_colors": player_colors
            })
        else:
            # Mock implementation with actual game logic
            import uuid
            from memory_game_logic import MemoryGame

            game_id = str(uuid.uuid4())
            game = MemoryGame(game_id, rows, cols, player_names, player_types, player_colors)

            # Store in global games dict
            from memory_game_logic import games
            games[game_id] = game

            return {
                "game_id": game_id,
                "message": "Game created successfully"
            }

    def get_game_state(self, game_id: str) -> Dict[str, Any]:
        """Get the current state of a game"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("get_game_state", {"game_id": game_id})
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].get_state()

    def flip_card(self, game_id: str, row: int, col: int) -> Dict[str, Any]:
        """Flip a card at the specified position"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("flip_card", {
                "game_id": game_id,
                "row": row,
                "col": col
            })
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].flip_card(row, col)

    def check_match(self, game_id: str) -> Dict[str, Any]:
        """Check if two flipped cards match"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("check_match", {"game_id": game_id})
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].check_match()

    def reset_flipped(self, game_id: str) -> Dict[str, Any]:
        """Reset/hide the currently flipped cards"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("reset_flipped", {"game_id": game_id})
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].reset_flipped()

    def next_player(self, game_id: str) -> Dict[str, Any]:
        """Move to the next player's turn"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("next_player", {"game_id": game_id})
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].next_player()

    def ai_guess(self, game_id: str) -> Dict[str, Any]:
        """Get an AI player's guess for the current turn"""
        if self.use_mcp_bridge:
            return self._call_mcp_tool("ai_guess", {"game_id": game_id})
        else:
            from memory_game_logic import games
            if game_id not in games:
                raise ValueError(f"Game {game_id} not found")
            return games[game_id].ai_guess()

    def _call_mcp_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call an MCP tool through the bridge server

        This is a placeholder for actual MCP integration.
        In production, this would use the MCP SDK or HTTP bridge.
        """
        raise NotImplementedError("MCP bridge not yet implemented. Set use_mcp_bridge=False to use local game logic.")

