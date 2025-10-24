"""
Memory Game Logic Implementation
This module contains the core game logic for the memory matching game.
"""

import random
from typing import List, Dict, Any, Tuple

# Global storage for active games
games = {}


class MemoryGame:
    """Represents a memory matching game instance"""

    def __init__(self, game_id: str, rows: int, cols: int,
                 player_names: List[str], player_types: List[str],
                 player_colors: List[str] = None):
        """Initialize a new memory game"""
        self.game_id = game_id
        self.rows = rows
        self.cols = cols

        if player_colors is None:
            player_colors = ['blue', 'purple', 'green'][:len(player_names)]

        self.players = [
            {"name": name, "type": ptype, "color": color, "score": 0}
            for name, ptype, color in zip(player_names, player_types, player_colors)
        ]
        self.current_player = 0
        self.status = "active"

        # Initialize grid
        self.grid = self._create_grid()

        # Track flipped cards
        self.flipped_positions = []

        # AI memory (for AI players)
        self.ai_memory = {}

    def _create_grid(self) -> List[List[Dict[str, Any]]]:
        """Create a shuffled grid of card pairs"""
        total_cards = self.rows * self.cols
        num_pairs = total_cards // 2

        # Create card values (emojis)
        emojis = ['🎮', '🎲', '🎯', '🎪', '🎨', '🎭', '🎬', '🎤',
                  '🎸', '🎹', '🎺', '🎻', '🎼', '🎵', '🎶', '🎧',
                  '🏀', '⚽', '🏈', '⚾', '🎾', '🏐', '🏉', '🎱',
                  '🍎', '🍊', '🍋', '🍌', '🍉', '🍇', '🍓', '🍒']

        # Create pairs
        values = (emojis * 2)[:total_cards]
        values = values[:num_pairs] * 2
        random.shuffle(values)

        # Create grid structure
        grid = []
        idx = 0
        for row in range(self.rows):
            grid_row = []
            for col in range(self.cols):
                grid_row.append({
                    "value": values[idx],
                    "flipped": False,
                    "matched": False
                })
                idx += 1
            grid.append(grid_row)

        return grid

    def get_state(self) -> Dict[str, Any]:
        """Get the current game state"""
        return {
            "game_id": self.game_id,
            "status": self.status,
            "rows": self.rows,
            "cols": self.cols,
            "grid": self.grid,
            "players": self.players,
            "current_player": self.current_player,
            "flipped_count": len(self.flipped_positions)
        }

    def flip_card(self, row: int, col: int) -> Dict[str, Any]:
        """Flip a card at the specified position"""
        # Validate position
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            raise ValueError(f"Invalid position: ({row}, {col})")

        cell = self.grid[row][col]

        # Check if already flipped or matched
        if cell["flipped"] or cell["matched"]:
            return {"message": "Card already flipped or matched"}

        # Check if already have 2 cards flipped
        if len(self.flipped_positions) >= 2:
            return {"message": "Already have 2 cards flipped. Check match first."}

        # Flip the card
        cell["flipped"] = True
        self.flipped_positions.append((row, col))

        # Store in AI memory
        self._remember_card(row, col, cell["value"])

        return {
            "message": f"Card flipped at ({row}, {col})",
            "value": cell["value"],
            "flipped_count": len(self.flipped_positions)
        }

    def check_match(self) -> Dict[str, Any]:
        """Check if the two flipped cards match"""
        if len(self.flipped_positions) != 2:
            return {
                "matched": False,
                "message": f"Need exactly 2 cards flipped, have {len(self.flipped_positions)}"
            }

        # Get the two flipped cards
        pos1, pos2 = self.flipped_positions
        card1 = self.grid[pos1[0]][pos1[1]]
        card2 = self.grid[pos2[0]][pos2[1]]

        # Check if they match
        if card1["value"] == card2["value"]:
            # Match found!
            card1["matched"] = True
            card2["matched"] = True
            card1["flipped"] = False
            card2["flipped"] = False

            # Award point to current player
            self.players[self.current_player]["score"] += 1

            # Clear flipped positions
            self.flipped_positions = []

            # Check if game is finished
            if self._all_matched():
                self.status = "finished"

            return {
                "matched": True,
                "message": "Match found!",
                "player": self.players[self.current_player]["name"],
                "game_finished": self.status == "finished"
            }
        else:
            # No match
            return {
                "matched": False,
                "message": "No match. Cards will be flipped back."
            }

    def reset_flipped(self) -> Dict[str, Any]:
        """Reset/hide the currently flipped cards"""
        for pos in self.flipped_positions:
            row, col = pos
            cell = self.grid[row][col]
            if not cell["matched"]:
                cell["flipped"] = False

        self.flipped_positions = []

        return {
            "message": "Flipped cards reset"
        }

    def next_player(self) -> Dict[str, Any]:
        """Move to the next player's turn"""
        self.current_player = (self.current_player + 1) % len(self.players)

        return {
            "message": f"Now {self.players[self.current_player]['name']}'s turn",
            "current_player": self.current_player,
            "player_name": self.players[self.current_player]["name"]
        }

    def ai_guess(self) -> Dict[str, Any]:
        """Get an AI player's guess"""
        current_player = self.players[self.current_player]
        player_type = current_player["type"]

        if player_type == "Human":
            raise ValueError("Cannot get AI guess for human player")

        # Find unmatched cards
        unmatched = []
        for row in range(self.rows):
            for col in range(self.cols):
                if not self.grid[row][col]["matched"] and not self.grid[row][col]["flipped"]:
                    unmatched.append((row, col))

        if not unmatched:
            raise ValueError("No unmatched cards available")

        if player_type == "AI Random":
            # Random selection
            pos = random.choice(unmatched)
            return {"row": pos[0], "col": pos[1]}

        elif player_type in ["AI Memory", "AI Champion", "AI Gemini"]:
            # Use memory to find matches
            if len(self.flipped_positions) == 0:
                # First card - try to pick one we remember
                for pos in unmatched:
                    if pos in self.ai_memory:
                        return {"row": pos[0], "col": pos[1]}
                # If no memory, pick random
                pos = random.choice(unmatched)
                return {"row": pos[0], "col": pos[1]}

            elif len(self.flipped_positions) == 1:
                # Second card - try to find matching pair
                first_pos = self.flipped_positions[0]
                first_value = self.grid[first_pos[0]][first_pos[1]]["value"]

                # Look for matching value in memory
                for pos, value in self.ai_memory.items():
                    if value == first_value and pos in unmatched and pos != first_pos:
                        return {"row": pos[0], "col": pos[1]}

                # No match in memory, pick random
                pos = random.choice(unmatched)
                return {"row": pos[0], "col": pos[1]}

        # Default: random
        pos = random.choice(unmatched)
        return {"row": pos[0], "col": pos[1]}

    def _remember_card(self, row: int, col: int, value: str):
        """Store card information in AI memory"""
        self.ai_memory[(row, col)] = value

    def _all_matched(self) -> bool:
        """Check if all cards have been matched"""
        for row in self.grid:
            for cell in row:
                if not cell["matched"]:
                    return False
        return True

