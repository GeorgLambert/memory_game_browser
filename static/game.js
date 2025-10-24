// Game state
let currentGameId = null;
let flippedCards = [];
let isProcessing = false;

// DOM Elements
const setupSection = document.getElementById('setup-section');
const gameSection = document.getElementById('game-section');
const gameBoard = document.getElementById('game-board');
const gameSetupForm = document.getElementById('game-setup-form');
const newGameBtn = document.getElementById('new-game-btn');
const playerNameDisplay = document.getElementById('player-name-display');
const scoresDiv = document.getElementById('scores');

// Event Listeners
gameSetupForm.addEventListener('submit', handleGameSetup);
newGameBtn.addEventListener('click', showSetup);

// Handle game setup
async function handleGameSetup(e) {
    e.preventDefault();

    const rows = parseInt(document.getElementById('rows').value);
    const cols = parseInt(document.getElementById('cols').value);
    const playerName = document.getElementById('player-name').value;
    const playerType = document.getElementById('player-type').value;

    // Validate even number of cards
    if ((rows * cols) % 2 !== 0) {
        showStatus('Error: Total number of cards must be even!', 'error');
        return;
    }

    try {
        const response = await fetch('/api/game/create', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                rows: rows,
                cols: cols,
                player_names: [playerName],
                player_types: [playerType]
            })
        });

        const data = await response.json();

        if (data.success) {
            currentGameId = data.game_id;
            showStatus('Game created successfully!', 'success');
            await startGame();
        } else {
            showStatus('Error creating game: ' + data.message, 'error');
        }
    } catch (error) {
        showStatus('Error: ' + error.message, 'error');
    }
}

// Start the game
async function startGame() {
    setupSection.classList.add('hidden');
    gameSection.classList.remove('hidden');
    await updateGameState();

    // If AI player, trigger AI move
    const state = await getGameState();
    if (state.players && state.players[state.current_player]?.type !== 'Human') {
        setTimeout(() => handleAITurn(), 1000);
    }
}

// Show setup section
function showSetup() {
    setupSection.classList.remove('hidden');
    gameSection.classList.add('hidden');
    currentGameId = null;
    flippedCards = [];
}

// Get current game state
async function getGameState() {
    if (!currentGameId) return null;

    try {
        const response = await fetch(`/api/game/${currentGameId}/state`);
        const data = await response.json();
        return data;
    } catch (error) {
        showStatus('Error fetching game state: ' + error.message, 'error');
        return null;
    }
}

// Update game display
async function updateGameState() {
    const state = await getGameState();
    if (!state) return;

    // Update current player display
    if (state.players && state.players.length > 0) {
        const currentPlayer = state.players[state.current_player];
        playerNameDisplay.textContent = `${currentPlayer.name} (${currentPlayer.type})`;
    }

    // Update scores
    if (state.players) {
        scoresDiv.innerHTML = state.players.map((player, idx) => {
            const activeClass = idx === state.current_player ? 'active' : '';
            return `<div class="player-score ${activeClass}">${player.name}: ${player.score} pairs</div>`;
        }).join('');
    }

    // Update game board
    if (state.grid && state.grid.length > 0) {
        renderGameBoard(state.grid);
    }

    // Check if game is finished
    if (state.status === 'finished') {
        const winner = state.players.reduce((prev, current) =>
            (prev.score > current.score) ? prev : current
        );
        showStatus(`Game Over! Winner: ${winner.name} with ${winner.score} pairs!`, 'success');
    }
}

// Render the game board
function renderGameBoard(grid) {
    const rows = grid.length;
    const cols = grid[0].length;

    gameBoard.style.gridTemplateColumns = `repeat(${cols}, 100px)`;
    gameBoard.style.gridTemplateRows = `repeat(${rows}, 100px)`;

    gameBoard.innerHTML = '';

    for (let row = 0; row < rows; row++) {
        for (let col = 0; col < cols; col++) {
            const cell = grid[row][col];
            const card = document.createElement('div');
            card.className = 'card';
            card.dataset.row = row;
            card.dataset.col = col;

            if (cell.matched) {
                card.classList.add('matched');
                card.textContent = cell.value;
            } else if (cell.flipped) {
                card.classList.add('flipped');
                card.textContent = cell.value;
            } else {
                card.classList.add('hidden-card');
                card.textContent = '?';
            }

            if (!cell.matched && !isProcessing) {
                card.addEventListener('click', () => handleCardClick(row, col));
            }

            gameBoard.appendChild(card);
        }
    }
}

// Handle card click
async function handleCardClick(row, col) {
    if (isProcessing) return;

    const state = await getGameState();
    if (!state) return;

    // Check if it's an AI player's turn
    const currentPlayer = state.players[state.current_player];
    if (currentPlayer.type !== 'Human') {
        showStatus("It's the AI's turn!", 'info');
        return;
    }

    // Check if already flipped or matched
    const cell = state.grid[row][col];
    if (cell.flipped || cell.matched) return;

    // Check if already have 2 cards flipped
    const flippedCount = state.grid.flat().filter(c => c.flipped && !c.matched).length;
    if (flippedCount >= 2) return;

    try {
        isProcessing = true;

        // Flip the card
        await fetch(`/api/game/${currentGameId}/flip`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ row, col })
        });

        await updateGameState();

        // Check if we now have 2 cards flipped
        const newState = await getGameState();
        const newFlippedCount = newState.grid.flat().filter(c => c.flipped && !c.matched).length;

        if (newFlippedCount === 2) {
            // Wait a moment to show both cards
            setTimeout(async () => {
                await checkMatch();
                isProcessing = false;
            }, 1000);
        } else {
            isProcessing = false;
        }
    } catch (error) {
        showStatus('Error flipping card: ' + error.message, 'error');
        isProcessing = false;
    }
}

// Check if flipped cards match
async function checkMatch() {
    try {
        const response = await fetch(`/api/game/${currentGameId}/check`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        const data = await response.json();

        if (data.matched) {
            showStatus('Match found!', 'success');
        } else {
            showStatus('No match. Try again!', 'info');
            // Reset flipped cards
            await fetch(`/api/game/${currentGameId}/reset`, {
                method: 'POST'
            });

            // Move to next player
            await fetch(`/api/game/${currentGameId}/next`, {
                method: 'POST'
            });
        }

        await updateGameState();

        // Check if next player is AI
        const state = await getGameState();
        if (state.status !== 'finished' && state.players[state.current_player].type !== 'Human') {
            setTimeout(() => handleAITurn(), 1000);
        }
    } catch (error) {
        showStatus('Error checking match: ' + error.message, 'error');
    }
}

// Handle AI turn
async function handleAITurn() {
    if (isProcessing) return;

    const state = await getGameState();
    if (!state || state.status === 'finished') return;

    const currentPlayer = state.players[state.current_player];
    if (currentPlayer.type === 'Human') return;

    isProcessing = true;
    showStatus(`${currentPlayer.name} is thinking...`, 'info');

    try {
        // Get AI's first guess
        const response1 = await fetch(`/api/game/${currentGameId}/ai-guess`);
        const guess1 = await response1.json();

        await fetch(`/api/game/${currentGameId}/flip`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ row: guess1.row, col: guess1.col })
        });

        await updateGameState();
        await new Promise(resolve => setTimeout(resolve, 800));

        // Get AI's second guess
        const response2 = await fetch(`/api/game/${currentGameId}/ai-guess`);
        const guess2 = await response2.json();

        await fetch(`/api/game/${currentGameId}/flip`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ row: guess2.row, col: guess2.col })
        });

        await updateGameState();
        await new Promise(resolve => setTimeout(resolve, 1000));

        // Check match
        await checkMatch();
        isProcessing = false;
    } catch (error) {
        showStatus('Error during AI turn: ' + error.message, 'error');
        isProcessing = false;
    }
}

// Show status message
function showStatus(message, type = 'info') {
    const statusDiv = document.getElementById('status-message');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type} show`;

    setTimeout(() => {
        statusDiv.classList.remove('show');
    }, 3000);
}

