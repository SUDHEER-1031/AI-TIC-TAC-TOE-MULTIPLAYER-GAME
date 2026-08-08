from random import choice
import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user, login_user, logout_user, login_required
from flask_socketio import SocketIO, emit, join_room
from config import Config
from models import db, login_manager
from models.user import User
from models.match import Match
from ai.minimax import best_move, winner, available_moves
from services.rooms import rooms, Room, create_code, check_winner


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    with app.app_context():
        db.create_all()
    return app


app = create_app()
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def save_result(result, opponent, mode="AI"):
    if not current_user.is_authenticated:
        return
    if result == "win": current_user.wins += 1
    elif result == "loss": current_user.losses += 1
    else: current_user.draws += 1
    db.session.add(Match(player_id=current_user.id, opponent=opponent, result=result, mode=mode))
    db.session.commit()


@app.route("/")
def index():
    leaderboard = User.query.order_by(User.wins.desc(), User.losses.asc()).limit(5).all()
    return render_template("index.html", leaderboard=leaderboard)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(username) > 30 or not username.replace("_", "").isalnum():
            flash("Username must be 3–30 letters, numbers, or underscores.", "danger")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
        elif User.query.filter_by(username=username).first():
            flash("That username is already taken.", "danger")
        else:
            user = User(username=username)
            user.set_password(password)
            db.session.add(user); db.session.commit()
            login_user(user)
            flash("Account created. Welcome!", "success")
            return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="Register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("auth.html", mode="Login")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    recent = Match.query.filter_by(player_id=current_user.id).order_by(Match.created_at.desc()).limit(8).all()
    return render_template("dashboard.html", recent=recent)


@app.route("/ai-game")
@login_required
def ai_game():
    return render_template("ai_game.html")


@app.route("/multiplayer")
@login_required
def multiplayer():
    return render_template("multiplayer.html")


@app.route("/leaderboard")
def leaderboard():
    players = User.query.order_by(User.wins.desc(), User.losses.asc(), User.created_at.asc()).all()
    return render_template("leaderboard.html", players=players)


@app.post("/api/ai-move")
@login_required
def ai_move():
    data = request.get_json(silent=True) or {}
    board = data.get("board", [])
    difficulty = data.get("difficulty", "hard")
    if not isinstance(board, list) or len(board) != 9 or any(cell not in ("", "X", "O") for cell in board):
        return jsonify(error="Invalid game board."), 400
    if winner(board) or not available_moves(board):
        return jsonify(error="This game has already finished."), 400
    choices_list = available_moves(board)
    if difficulty == "easy":
        move = choice(choices_list)
    elif difficulty == "medium" and choice([True, False]):
        move = choice(choices_list)
    else:
        move = best_move(board[:])
    return jsonify(move=move)


@app.post("/api/result")
@login_required
def record_result():
    data = request.get_json(silent=True) or {}
    result = data.get("result")
    if result not in {"win", "loss", "draw"}:
        return jsonify(error="Invalid result."), 400
    save_result(result, "Computer", "AI")
    return jsonify(ok=True)


@socketio.on("create_room")
def create_room_event(data):
    code = create_code()
    room = Room(code=code)
    room.players[request.sid] = {"symbol": "X", "name": data.get("name", "Player 1")[:30]}
    rooms[code] = room
    join_room(code)
    emit("room_joined", {"code": code, "symbol": "X", "players": list(room.players.values())})


@socketio.on("join_room")
def join_room_event(data):
    code = str(data.get("code", "")).upper().strip()
    room = rooms.get(code)
    if not room:
        emit("room_error", {"message": "Room not found."}); return
    if len(room.players) >= 2:
        emit("room_error", {"message": "This room is full."}); return
    room.players[request.sid] = {"symbol": "O", "name": data.get("name", "Player 2")[:30]}
    join_room(code)
    payload = {"code": code, "symbol": "O", "players": list(room.players.values()), "board": room.board, "turn": room.turn}
    emit("room_joined", payload)
    emit("game_state", {"board": room.board, "turn": room.turn, "players": list(room.players.values())}, to=code)


@socketio.on("make_move")
def multiplayer_move(data):
    code, index = str(data.get("code", "")).upper(), data.get("index")
    room = rooms.get(code)
    if not room or request.sid not in room.players or not isinstance(index, int) or index not in range(9): return
    symbol = room.players[request.sid]["symbol"]
    if room.finished or symbol != room.turn or room.board[index]: return
    room.board[index] = symbol
    result, line = check_winner(room.board)
    if result:
        room.finished = True
        emit("game_over", {"result": result, "line": line, "board": room.board}, to=code)
    else:
        room.turn = "O" if room.turn == "X" else "X"
        emit("game_state", {"board": room.board, "turn": room.turn}, to=code)


@socketio.on("restart_room")
def restart_room(data):
    room = rooms.get(str(data.get("code", "")).upper())
    if room and request.sid in room.players:
        room.board, room.turn, room.finished = [""] * 9, "X", False
        emit("game_state", {"board": room.board, "turn": room.turn}, to=room.code)


if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=True, allow_unsafe_werkzeug=True)
