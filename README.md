# NEXUS XO — AI Tic Tac Toe

A complete final-year project built with Flask, SQLite, Socket.IO, and an unbeatable Minimax AI.

## Features

- Register / login with encrypted passwords
- AI game: Easy, Medium, and Hard (Minimax with alpha-beta pruning)
- Private real-time multiplayer rooms with Socket.IO
- Player statistics, match history, and leaderboard
- Responsive dark gaming UI

## Run in VS Code

1. Open this `AI_Tic_Tac_Toe` folder in VS Code.
2. Open the terminal in VS Code and run:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python app.py
   ```

3. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically in the `instance` folder the first time the app starts.

## Test online multiplayer

Open the site in two browser windows. Log in with two accounts, create a room from one window, then join its code from the other.

## Important for deployment

Before publishing the project, set an environment variable named `SECRET_KEY` to a long random value and set `debug=False` in `app.py`.
