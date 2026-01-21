#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Memory Persistence Validator for Charlie Orchestrator Stop Hook

Captures all agents created during a Charlie orchestration session and persists
memory to .claude/memory/ structure for future reference and learning.

Memory Structure Created:
.claude/memory/
├── sessions/
│   └── {session_id}/
│       ├── session.json      # Session metadata
│       ├── agents/           # One file per agent
│       │   └── {agent_name}.json
│       └── summary.md        # Human-readable summary
├── agents/                   # Index by agent name
│   └── {agent_name}/
│       └── history.json      # All sessions this agent was used
└── index.json                # Global index

Outputs JSON decision for Claude Code Stop hook:
- {"decision": "block", "reason": "..."} to block and retry
- {} to allow completion

This validator does NOT block if no agents were created - it only blocks on
actual persistence failures.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

# Log file in same directory as this script
LOG_FILE = Path(__file__).parent / "memory-persistence-validator.log"

# Memory root directory (relative to project root)
MEMORY_ROOT = Path(".claude/memory")


def log(message: str):
    """Append timestamped message to log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")


def generate_session_id() -> str:
    """Generate a session ID based on current timestamp."""
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def read_charlie_agents() -> List[Dict[str, Any]]:
    """
    Read Charlie agent registry from .charlie/agents.db
    Falls back to reading from Charlie MCP if available.

    Returns list of agent metadata dictionaries.
    """
    agents = []

    # Try reading from .charlie/agents.db (SQLite database)
    charlie_db = Path(".charlie/agents.db")
    if charlie_db.exists():
        try:
            import sqlite3
            conn = sqlite3.connect(str(charlie_db))
            cursor = conn.cursor()

            # Read agents table
            cursor.execute("""
                SELECT agent_id, name, template, model, system_prompt,
                       project_path, created_at, updated_at
                FROM agents
            """)

            for row in cursor.fetchall():
                agent = {
                    "agent_id": row[0],
                    "name": row[1],
                    "template": row[2],
                    "model": row[3],
                    "system_prompt": row[4],
                    "project_path": row[5],
                    "created_at": row[6],
                    "updated_at": row[7],
                }
                agents.append(agent)

            conn.close()
            log(f"Read {len(agents)} agents from .charlie/agents.db")

        except Exception as e:
            log(f"Failed to read .charlie/agents.db: {e}")

    # Alternative: Try reading from .charlie/agent-registry.json if it exists
    if not agents:
        registry_file = Path(".charlie/agent-registry.json")
        if registry_file.exists():
            try:
                registry_data = json.loads(registry_file.read_text())
                agents = registry_data.get("agents", [])
                log(f"Read {len(agents)} agents from .charlie/agent-registry.json")
            except Exception as e:
                log(f"Failed to read .charlie/agent-registry.json: {e}")

    return agents


def create_memory_structure(session_id: str, agents: List[Dict[str, Any]]) -> List[str]:
    """
    Create the memory structure for this session.

    Returns list of error messages (empty if successful).
    """
    errors = []

    try:
        # Create directory structure
        memory_root = MEMORY_ROOT
        memory_root.mkdir(parents=True, exist_ok=True)

        session_dir = memory_root / "sessions" / session_id
        session_dir.mkdir(parents=True, exist_ok=True)

        agents_dir = session_dir / "agents"
        agents_dir.mkdir(parents=True, exist_ok=True)

        # Create session.json
        session_metadata = {
            "session_id": session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent_count": len(agents),
            "agent_names": [agent.get("name") for agent in agents],
        }

        session_file = session_dir / "session.json"
        session_file.write_text(json.dumps(session_metadata, indent=2))
        log(f"✓ Created session.json with {len(agents)} agents")

        # Create individual agent files
        for agent in agents:
            agent_name = agent.get("name", "unknown")
            agent_file = agents_dir / f"{agent_name}.json"

            agent_data = {
                "name": agent_name,
                "session_id": session_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metadata": agent,
            }

            agent_file.write_text(json.dumps(agent_data, indent=2))
            log(f"✓ Created agent file: {agent_name}.json")

            # Update agent history index
            agent_history_dir = memory_root / "agents" / agent_name
            agent_history_dir.mkdir(parents=True, exist_ok=True)

            history_file = agent_history_dir / "history.json"
            history = []

            if history_file.exists():
                try:
                    history = json.loads(history_file.read_text())
                except Exception as e:
                    log(f"Warning: Could not read existing history for {agent_name}: {e}")

            # Append this session
            history.append({
                "session_id": session_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "template": agent.get("template"),
                "model": agent.get("model"),
            })

            history_file.write_text(json.dumps(history, indent=2))
            log(f"✓ Updated agent history: {agent_name}")

        # Create summary.md
        summary_content = generate_summary(session_id, agents)
        summary_file = session_dir / "summary.md"
        summary_file.write_text(summary_content)
        log(f"✓ Created summary.md")

        # Update global index
        update_global_index(session_id, agents)
        log(f"✓ Updated global index")

    except Exception as e:
        error_msg = f"Failed to create memory structure: {e}"
        errors.append(error_msg)
        log(f"✗ {error_msg}")

    return errors


def generate_summary(session_id: str, agents: List[Dict[str, Any]]) -> str:
    """Generate a human-readable summary of the session."""
    lines = [
        f"# Session Summary: {session_id}",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        f"**Agents Created:** {len(agents)}",
        "",
    ]

    if agents:
        lines.append("## Agents")
        lines.append("")
        for agent in agents:
            name = agent.get("name", "unknown")
            template = agent.get("template", "N/A")
            model = agent.get("model", "N/A")

            lines.append(f"### {name}")
            lines.append(f"- **Template:** {template}")
            lines.append(f"- **Model:** {model}")
            lines.append(f"- **Created:** {agent.get('created_at', 'N/A')}")
            lines.append("")
    else:
        lines.append("_No agents were created in this session._")
        lines.append("")

    return "\n".join(lines)


def update_global_index(session_id: str, agents: List[Dict[str, Any]]):
    """Update the global index.json with this session."""
    index_file = MEMORY_ROOT / "index.json"

    index_data = {"sessions": [], "agents": {}}

    if index_file.exists():
        try:
            index_data = json.loads(index_file.read_text())
        except Exception as e:
            log(f"Warning: Could not read existing index: {e}")

    # Add this session
    session_entry = {
        "session_id": session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent_count": len(agents),
        "agent_names": [agent.get("name") for agent in agents],
    }

    # Ensure sessions is a list
    if not isinstance(index_data.get("sessions"), list):
        index_data["sessions"] = []

    index_data["sessions"].append(session_entry)

    # Update agent index
    if not isinstance(index_data.get("agents"), dict):
        index_data["agents"] = {}

    for agent in agents:
        agent_name = agent.get("name", "unknown")
        if agent_name not in index_data["agents"]:
            index_data["agents"][agent_name] = []

        index_data["agents"][agent_name].append(session_id)

    index_file.write_text(json.dumps(index_data, indent=2))


def validate_memory_persisted(session_id: str, agents: List[Dict[str, Any]]) -> List[str]:
    """
    Validate that all memory files were created correctly.

    Returns list of error messages (empty if successful).
    """
    errors = []

    session_dir = MEMORY_ROOT / "sessions" / session_id

    # Check session.json exists
    session_file = session_dir / "session.json"
    if not session_file.exists():
        errors.append(f"session.json not found: {session_file}")
    else:
        try:
            session_data = json.loads(session_file.read_text())
            if session_data.get("session_id") != session_id:
                errors.append(f"session.json has wrong session_id")
        except Exception as e:
            errors.append(f"session.json is invalid: {e}")

    # Check agent files exist
    agents_dir = session_dir / "agents"
    for agent in agents:
        agent_name = agent.get("name", "unknown")
        agent_file = agents_dir / f"{agent_name}.json"

        if not agent_file.exists():
            errors.append(f"Agent file not found: {agent_name}.json")
        else:
            try:
                agent_data = json.loads(agent_file.read_text())
                if agent_data.get("name") != agent_name:
                    errors.append(f"Agent file {agent_name}.json has wrong name")
            except Exception as e:
                errors.append(f"Agent file {agent_name}.json is invalid: {e}")

    # Check summary.md exists
    summary_file = session_dir / "summary.md"
    if not summary_file.exists():
        errors.append(f"summary.md not found")

    # Check global index exists
    index_file = MEMORY_ROOT / "index.json"
    if not index_file.exists():
        errors.append(f"index.json not found")

    return errors


def main():
    log("=" * 70)
    log("MEMORY PERSISTENCE VALIDATOR - STOP HOOK TRIGGERED")
    log(f"sys.argv: {sys.argv}")

    # Read hook input from stdin
    try:
        stdin_data = sys.stdin.read()
        log(f"stdin_data length: {len(stdin_data)}")
        if stdin_data.strip():
            hook_input = json.loads(stdin_data)
            log(f"hook_input keys: {list(hook_input.keys())}")
            log(f"hook_event: {hook_input.get('hook_event_name')}")
        else:
            hook_input = {}
            log("hook_input: (empty)")
    except json.JSONDecodeError as e:
        hook_input = {}
        log(f"JSON decode error: {e}")
    except Exception as e:
        hook_input = {}
        log(f"Error reading stdin: {e}")

    # Generate session ID
    session_id = generate_session_id()
    log(f"Session ID: {session_id}")

    # Read Charlie agents
    log("Reading Charlie agent registry...")
    agents = read_charlie_agents()

    if not agents:
        log("No agents found in this session - skipping memory persistence")
        log("RESULT: PASS (no agents to persist)")
        print(json.dumps({}))
        return

    log(f"Found {len(agents)} agents to persist")
    for agent in agents:
        log(f"  - {agent.get('name')} (template: {agent.get('template')}, model: {agent.get('model')})")

    # Create memory structure
    log("Creating memory structure...")
    creation_errors = create_memory_structure(session_id, agents)

    if creation_errors:
        log(f"RESULT: BLOCK ({len(creation_errors)} creation errors)")
        for err in creation_errors:
            log(f"  ✗ {err}")
        print(json.dumps({
            "decision": "block",
            "reason": f"Memory persistence failed:\n" + "\n".join(creation_errors)
        }))
        return

    # Validate memory was persisted correctly
    log("Validating memory persistence...")
    validation_errors = validate_memory_persisted(session_id, agents)

    if validation_errors:
        log(f"RESULT: BLOCK ({len(validation_errors)} validation errors)")
        for err in validation_errors:
            log(f"  ✗ {err}")
        print(json.dumps({
            "decision": "block",
            "reason": f"Memory validation failed:\n" + "\n".join(validation_errors)
        }))
        return

    # Success!
    log(f"RESULT: PASS - Memory persisted successfully for {len(agents)} agents")
    log(f"  Session: {session_id}")
    log(f"  Location: {MEMORY_ROOT}/sessions/{session_id}/")
    print(json.dumps({}))


if __name__ == "__main__":
    main()
