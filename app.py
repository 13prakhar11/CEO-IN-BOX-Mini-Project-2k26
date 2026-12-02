import os
import sqlite3
import json
import tempfile
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from dotenv import load_dotenv

from agents import auto_ceo_graph

load_dotenv()

app = Flask(__name__)
# Secret key loaded from environment for production security
app.secret_key = os.getenv("FLASK_SECRET_KEY", "super_secret_enterprise_key")

DB_PATH = "auto_ceo_memory.sqlite"


def init_timestamp_store():
    """Creates a lightweight timestamp table inside auto_ceo_memory.sqlite without touching LangGraph tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS session_timestamps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            secure_thread_id TEXT UNIQUE,
            owner TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


init_timestamp_store()


@app.route('/welcome')
def welcome():
    return render_template('welcome.html')

# ==========================================
# 1. AUTHENTICATION GATEWAY
# ==========================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Check database for user credentials
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # We check if the users table exists first, just in case init_db.py wasn't run
        try:
            cursor.execute("SELECT role FROM users WHERE username = ? AND password = ?", (username, password))
            user = cursor.fetchone()
        except sqlite3.OperationalError:
            flash('Database not initialized. Please run init_db.py first.')
            return render_template('login.html')
        finally:
            conn.close()

        if user:
            session['logged_in'] = True
            session['username'] = username
            session['role'] = user[0]  # 'admin' or 'user'
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Access denied.')

    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        try:
            # Check if the username is already taken
            cursor.execute("SELECT username FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                flash('Username already exists. Please choose another.')
                return redirect(url_for('signup'))

            # Insert the new user with a standard 'user' role
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, password, 'user')
            )
            conn.commit()

            flash('Account created successfully! You can now log in.')
            return redirect(url_for('login'))

        except sqlite3.OperationalError:
            flash('Database error. Please ensure init_db.py was run.')
        finally:
            conn.close()

    return render_template('signup.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ==========================================
# 2. MAIN EXECUTIVE SIMULATOR (DASHBOARD)
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def dashboard():
    # Protect route: Kick unauthenticated users back to login
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    result = None

    if request.method == 'POST':
        # Grab inputs from the UI
        scenario = request.form.get('scenario')
        crisis = request.form.get('crisis')
        user_query = request.form.get('user_query')
        raw_session_id = request.form.get('session_id')

        # Inject inputs into the LangGraph state
        initial_state = {
            "scenario_input": scenario,
            "crisis_event": crisis,
            "user_query": user_query
        }

        # Tag the thread_id with the username to track ownership
        # E.g., if client1 enters 'SESS_005', it saves as 'client1_SESS_005'
        secure_thread_id = f"{session['username']}_{raw_session_id}"
        config = {"configurable": {"thread_id": secure_thread_id}}

        # Execute the multi-agent pipeline
        final_state = auto_ceo_graph.invoke(initial_state, config=config)

        # Record exact execution date & timestamp
        recorded_at = datetime.now().strftime("%d %b %Y · %H:%M:%S")
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO session_timestamps (secure_thread_id, owner, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(secure_thread_id) DO UPDATE SET created_at = excluded.created_at
            """,
            (secure_thread_id, session['username'], recorded_at)
        )
        conn.commit()
        conn.close()

        # Extract all department briefings and final CEO/Auditor decisions
        result = {
            "market": final_state.get("market_output", {}),
            "finance": final_state.get("finance_output", {}),
            "operations": final_state.get("operations_output", {}),
            "risk": final_state.get("risk_output", {}),
            "decision": final_state.get("executive_decision", {}),
            "audit": final_state.get("evaluation_report", {}),
            "created_at": recorded_at
        }

    return render_template("dashboard.html", result=result)


# ==========================================
# 3. SYSTEM LOGS, USER HISTORY & DB BACKUP
# ==========================================
@app.route('/history')
def user_history():
    # Private history for standard users
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    logs = fetch_logs(filter_user=session['username'])
    return render_template('admin.html', logs=logs, page_title="My Run History")


@app.route('/admin')
def admin_panel():
    # Global tracking for Admins only
    if not session.get('logged_in') or session.get('role') != 'admin':
        return "Unauthorized Access. Administrator privileges required.", 403

    logs = fetch_logs(filter_user=None)  # Fetch everything
    return render_template('admin.html', logs=logs, page_title="Global System Logs")


@app.route('/backup')
def backup_database():
    # Admin-only timestamped SQLite snapshot export
    if not session.get('logged_in') or session.get('role') != 'admin':
        return "Unauthorized Access. Administrator privileges required.", 403

    if not os.path.exists(DB_PATH):
        flash("Database file not found.")
        return redirect(url_for('admin_panel'))

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"auto_ceo_memory_{stamp}.sqlite"

    # Use SQLite's safe online backup API to prevent locked/corrupted copies
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".sqlite")
    tmp_path = tmp_file.name
    tmp_file.close()

    src_conn = sqlite3.connect(DB_PATH)
    dst_conn = sqlite3.connect(tmp_path)
    src_conn.backup(dst_conn)
    dst_conn.close()
    src_conn.close()

    return send_file(
        tmp_path,
        as_attachment=True,
        download_name=backup_filename,
        mimetype="application/x-sqlite3"
    )


def fetch_logs(filter_user=None):
    """Helper function to pull and decode LangGraph states via get_state() with timestamps"""
    logs = []
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Load saved timestamps lookup map
        cursor.execute("SELECT secure_thread_id, created_at FROM session_timestamps ORDER BY id DESC")
        ts_rows = cursor.fetchall()
        timestamp_map = {r[0]: r[1] for r in ts_rows}
        ordered_known_ids = [r[0] for r in ts_rows]

        # If standard user, only fetch threads starting with their username
        if filter_user:
            cursor.execute(
                "SELECT DISTINCT thread_id FROM checkpoints WHERE thread_id LIKE ? ORDER BY thread_id DESC",
                (f"{filter_user}_%",)
            )
        else:
            # If admin, fetch all threads
            cursor.execute("SELECT DISTINCT thread_id FROM checkpoints ORDER BY thread_id DESC")

        checkpoint_ids = [row[0] for row in cursor.fetchall()]

        # Sort newest first based on session_timestamps order, keeping legacy threads at the bottom
        known_set = set(ordered_known_ids)
        sorted_threads = [tid for tid in ordered_known_ids if tid in checkpoint_ids] + [
            tid for tid in checkpoint_ids if tid not in known_set
        ]

        for thread_id in sorted_threads:
            # Let LangGraph handle the secure decoding of the binary data
            config = {"configurable": {"thread_id": thread_id}}
            state_snapshot = auto_ceo_graph.get_state(config)
            state_values = state_snapshot.values

            if state_values:
                # Strip the username prefix for display purposes on the frontend
                display_thread = thread_id.split('_', 1)[-1] if '_' in thread_id else thread_id

                # Resolve timestamp from our table, LangGraph's built-in created_at, or fallback
                ts = timestamp_map.get(thread_id)
                if not ts and getattr(state_snapshot, "created_at", None):
                    try:
                        dt = datetime.fromisoformat(state_snapshot.created_at.replace("Z", "+00:00"))
                        ts = dt.astimezone().strftime("%d %b %Y · %H:%M:%S")
                    except Exception:
                        ts = str(state_snapshot.created_at)
                if not ts:
                    ts = "Legacy record"

                logs.append({
                    "owner": thread_id.split('_')[0] if '_' in thread_id else "unknown",
                    "thread_id": display_thread,
                    "created_at": ts,
                    "scenario": state_values.get("scenario_input", "No scenario found"),
                    "resolution": state_values.get("executive_decision", {}).get("final_board_resolution", "Pending..."),
                    "verdict": state_values.get("evaluation_report", {}).get("verdict", "N/A")
                })

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

    return logs


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)