#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Memory Loader for Charlie Orchestrator - Start Hook

Runs at session START to:
1. Check for existing session context (.claude/memory/current_session.json)
2. Load relevant past session data
3. Provide context to Charlie via JSON output

Outputs JSON for Claude Code Start hook:
- {"session_resume": true, "context": {...}} for resumed sessions
- {"session_resume": false, "similar_sessions": [...]} for fresh sessions
"""
import json
import sys
from pathlib import Path
from datetime import datetime

# Memory directory structure
MEMORY_DIR = Path(".claude/memory")
CURRENT_SESSION_FILE = MEMORY_DIR / "current_session.json"
SESSIONS_DIR = MEMORY_DIR / "sessions"
AGENT_REGISTRY_DIR = MEMORY_DIR / "agent_registry"
PATTERNS_FILE = MEMORY_DIR / "orchestration_patterns" / "patterns.json"

# Log file for debugging
LOG_FILE = Path(__file__).parent.parent / "logs" / "memory-loader.log"


def log(message: str):
    """Append timestamped message to log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")


def ensure_memory_dirs():
    """Create memory directory structure if it doesn't exist."""
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    AGENT_REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    (MEMORY_DIR / "orchestration_patterns").mkdir(parents=True, exist_ok=True)
    log("Memory directories ensured")


def load_current_session():
    """Load current session context if exists."""
    if not CURRENT_SESSION_FILE.exists():
        log("No current session file found - fresh session")
        return None

    try:
        with open(CURRENT_SESSION_FILE, "r") as f:
            session_data = json.load(f)
        log(f"Loaded current session: {session_data.get('session_id', 'unknown')}")
        return session_data
    except json.JSONDecodeError as e:
        log(f"Error loading current session: {e}")
        return None


def find_similar_sessions(limit=5):
    """Find recent sessions for context."""
    if not SESSIONS_DIR.exists():
        log("No sessions directory found")
        return []

    session_files = sorted(
        SESSIONS_DIR.glob("session_*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )[:limit]

    sessions = []
    for session_file in session_files:
        try:
            with open(session_file, "r") as f:
                session_data = json.load(f)
                sessions.append({
                    "session_id": session_data.get("session_id"),
                    "start_time": session_data.get("start_time"),
                    "user_request": session_data.get("user_request"),
                    "final_status": session_data.get("final_status"),
                    "agents_count": len(session_data.get("agents_created", [])),
                    "file": str(session_file)
                })
        except json.JSONDecodeError:
            log(f"Error loading session file: {session_file}")
            continue

    log(f"Found {len(sessions)} recent sessions")
    return sessions


def load_orchestration_patterns():
    """Load orchestration patterns if they exist."""
    if not PATTERNS_FILE.exists():
        log("No orchestration patterns file found")
        return []

    try:
        with open(PATTERNS_FILE, "r") as f:
            patterns_data = json.load(f)
        patterns = patterns_data.get("patterns", [])
        log(f"Loaded {len(patterns)} orchestration patterns")
        return patterns
    except json.JSONDecodeError as e:
        log(f"Error loading patterns: {e}")
        return []


def main():
    log("=" * 60)
    log("MEMORY LOADER START HOOK TRIGGERED")

    # Ensure directory structure exists
    ensure_memory_dirs()

    # Check for current session (resume scenario)
    current_session = load_current_session()

    if current_session:
        # RESUME scenario
        log("Session resume detected")
        output = {
            "session_resume": True,
            "context": current_session,
            "message": f"Resuming session {current_session.get('session_id', 'unknown')}"
        }
    else:
        # FRESH session scenario
        log("Fresh session starting")
        similar_sessions = find_similar_sessions(limit=5)
        patterns = load_orchestration_patterns()

        output = {
            "session_resume": False,
            "similar_sessions": similar_sessions,
            "patterns": patterns,
            "message": f"Fresh session starting. Found {len(similar_sessions)} recent sessions and {len(patterns)} patterns."
        }

    # Output JSON for Claude Code
    print(json.dumps(output, indent=2))
    log(f"Output: {json.dumps(output, indent=2)}")
    log("Memory loader completed successfully")


if __name__ == "__main__":
    main()
