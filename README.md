# Charlie Memory Persistence System

A complete memory persistence solution for the Charlie orchestrator agent in Claude Code. This system captures all agent creation, execution, and results across sessions, enabling true continuity, learning, and institutional knowledge building.

## What This Does

The Charlie Memory System transforms the Charlie orchestrator from a stateless agent into a **learning system** that:

- ✅ **Persists every orchestration session** - Captures agents created, commands sent, and outcomes
- ✅ **Enables session resumption** - Pick up where you left off, even after restarting
- ✅ **Learns from history** - Query past sessions to avoid repeating mistakes
- ✅ **Tracks agent performance** - Monitor success rates, patterns, and optimal configurations
- ✅ **Builds institutional knowledge** - Create a searchable database of orchestration patterns

## How It Works

The system uses **Claude Code hooks** to automatically persist memory at strategic points:

### 1. **Start Hook** (Session Begin)
- Runs `memory-loader.py` when Charlie starts
- Checks for previous session context
- Loads relevant past sessions and patterns
- Provides context for session resumption

### 2. **Stop Hook** (Session End)
- Runs `memory-persistence-validator.py` when session completes
- Reads Charlie's agent registry (.charlie/agents.db)
- Creates structured memory files in `.claude/memory/`
- Validates persistence succeeded before allowing completion

## Memory Structure

All memory is stored in `.claude/memory/` with this organization:

```
.claude/memory/
├── sessions/              # Session records by ID
│   └── {session_id}/
│       ├── session.json   # Session metadata
│       ├── agents/        # One file per agent
│       │   └── {agent_name}.json
│       └── summary.md     # Human-readable summary
├── agents/                # Agent-indexed history
│   └── {agent_name}/
│       └── history.json   # All sessions using this agent
└── index.json             # Global index for fast queries
```

### Memory Schema Example

**session.json**
```json
{
  "session_id": "20260121_143052",
  "timestamp": "2026-01-21T14:30:52Z",
  "agent_count": 2,
  "agent_names": ["scout-agent", "build-agent"]
}
```

**agents/{agent-name}.json**
```json
{
  "name": "scout-agent",
  "session_id": "20260121_143052",
  "timestamp": "2026-01-21T14:30:52Z",
  "metadata": {
    "agent_id": "abc123",
    "template": "scout-report-suggest",
    "model": "claude-sonnet-4-5",
    "project_path": "/workspace/...",
    "created_at": "2026-01-21T14:30:52Z"
  }
}
```

**agents/{agent-name}/history.json**
```json
[
  {
    "session_id": "20260121_143052",
    "timestamp": "2026-01-21T14:30:52Z",
    "template": "scout-report-suggest",
    "model": "claude-sonnet-4-5"
  }
]
```

## Installation

### Quick Setup

Copy the entire `.claude/` directory from this repository to your project:

```bash
# From within your project directory
cp -r /path/to/charlie-memory-system/.claude ./
```

This installs:
- ✅ Hooks (Start and Stop)
- ✅ Charlie agent template with memory
- ✅ Memory architecture documentation

### Manual Setup

If you prefer to set up manually:

1. **Create directory structure**:
   ```bash
   mkdir -p .claude/hooks/validators
   mkdir -p .claude/hooks/session
   mkdir -p .claude/agents
   mkdir -p .claude/memory
   ```

2. **Copy hook files**:
   ```bash
   cp charlie-memory-system/.claude/hooks/validators/memory-persistence-validator.py .claude/hooks/validators/
   cp charlie-memory-system/.claude/hooks/session/memory-loader.py .claude/hooks/session/
   ```

3. **Copy agent template**:
   ```bash
   cp charlie-memory-system/.claude/agents/charlie-with-memory.md .claude/agents/
   ```

4. **Copy documentation**:
   ```bash
   cp charlie-memory-system/.claude/memory/ARCHITECTURE.md .claude/memory/
   ```

### Verify Installation

Make hook scripts executable:
```bash
chmod +x .claude/hooks/validators/memory-persistence-validator.py
chmod +x .claude/hooks/session/memory-loader.py
```

Test the hooks:
```bash
# Test memory loader (Start hook)
uv run .claude/hooks/session/memory-loader.py

# Test persistence validator (Stop hook)
echo '{}' | uv run .claude/hooks/validators/memory-persistence-validator.py
```

## Usage

### Starting Charlie with Memory

In Claude Code, use the `charlie` agent from `.claude/agents/charlie-with-memory.md`:

```
/agent charlie
```

The agent will automatically:
1. Load memory on start (via Start hook)
2. Track all agents created during orchestration
3. Persist memory on completion (via Stop hook)

### Example Session

```
User: "Review the authentication PR and run tests"

Charlie: "Loading memory...
Found 2 similar past sessions involving authentication.
Based on past patterns, I recommend:
- Scout agent to analyze changes (worked well in session 20260115)
- Test agent to run full suite (100% success rate)

Creating scout-auth agent..."

[Charlie creates agents, executes orchestration]

Charlie: "Session complete. Persisting memory...
✓ Session record: sessions/20260121_143052/
✓ Agent registry updated: 2 agents logged
✓ Ready for Stop hook validation"

[Stop hook validates and allows completion]
```

### Querying Past Sessions

Charlie can query memory to learn from past orchestrations:

```bash
# Find all sessions
cat .claude/memory/index.json | jq '.sessions'

# Find sessions with specific agent
cat .claude/memory/index.json | jq '.agents["code-reviewer"]'

# Read a session summary
cat .claude/memory/sessions/20260121_143052/summary.md

# Check agent history
cat .claude/memory/agents/scout-agent/history.json
```

### Session Resumption

If a session is interrupted, Charlie can resume:

```
User: "Continue where we left off"

Charlie: "Loading previous session context...
Session: 20260121_143052
Progress:
✓ scout-auth: Completed
⏳ build-oauth: In progress
⏸ Pending: Run tests

Checking status of build-oauth agent..."
```

## How Hooks Work

### Start Hook (memory-loader.py)

**Purpose**: Load context at session start

**How it works**:
1. Checks for `.claude/memory/current_session.json` (resume signal)
2. If found, loads full session context for resumption
3. If not found, queries recent sessions and patterns
4. Outputs JSON with context for Charlie

**Configuration** (in agent template):
```yaml
hooks:
  Start:
    - hooks:
        - type: command
          command: "uv run \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session/memory-loader.py"
```

### Stop Hook (memory-persistence-validator.py)

**Purpose**: Persist session memory and validate

**How it works**:
1. Reads Charlie's agent registry (`.charlie/agents.db`)
2. Generates unique session ID (format: `YYYYMMDD_HHMMSS`)
3. Creates memory structure in `.claude/memory/`
4. Validates all files created correctly
5. Returns `{}` (allow) or `{"decision": "block", "reason": "..."}` (retry)

**Configuration** (in agent template):
```yaml
hooks:
  Stop:
    - hooks:
        - type: command
          command: "uv run \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/validators/memory-persistence-validator.py"
```

**Key Behavior**:
- ✅ Does NOT block if no agents were created (normal sessions)
- ✅ Only blocks if persistence fails (file errors, validation failures)
- ✅ Logs everything to `.claude/hooks/validators/memory-persistence-validator.log`

## Architecture Deep Dive

For complete technical documentation, see [ARCHITECTURE.md](.claude/memory/ARCHITECTURE.md), which covers:

- **Complete memory schemas** with JSON examples
- **Session resumption workflows** with code samples
- **Query patterns** for finding past sessions
- **Performance considerations** (indexing, caching, lazy loading)
- **Cleanup strategies** (age-based, size-based, archival)
- **Advanced features** (search, visualization, insights)

## Example Memory Data

See `.claude/memory/examples/` for real-world examples:

- **index.json** - Global index with 3 sessions
- **sessions/20260121_204350/** - Complete session with 2 agents

## Troubleshooting

### Hook Not Running

**Problem**: Stop hook doesn't execute

**Solution**: Verify hook configuration in agent template:
```bash
grep -A 5 "hooks:" .claude/agents/charlie-with-memory.md
```

### Permission Errors

**Problem**: Hooks can't write to .claude/memory/

**Solution**: Check directory permissions:
```bash
chmod -R u+w .claude/memory/
```

### Validation Failures

**Problem**: Stop hook blocks with validation errors

**Solution**: Check the log file:
```bash
tail -n 50 .claude/hooks/validators/memory-persistence-validator.log
```

Common causes:
- Charlie agent registry (.charlie/agents.db) not found
- Disk full or write permissions issue
- JSON encoding error in agent metadata

### No Agents Persisted

**Problem**: Session completes but no memory files created

**Solution**: This is normal if no agents were created. The hook only persists when Charlie actually creates agents via `mcp__charlie__create_agent`.

To verify, check the log:
```bash
grep "No agents found" .claude/hooks/validators/memory-persistence-validator.log
```

## Advanced Usage

### Custom Agent Templates

Create your own agent templates that use memory:

```markdown
---
name: my-custom-agent
model: sonnet
tools: mcp__charlie__*, Read, Write
hooks:
  Start:
    - hooks:
        - type: command
          command: "uv run \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session/memory-loader.py"
  Stop:
    - hooks:
        - type: command
          command: "uv run \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/validators/memory-persistence-validator.py"
---

# Your custom system prompt here
# Reference memory with: Read .claude/memory/index.json
```

### Memory Cleanup

Automatically clean old sessions:

```bash
# Delete sessions older than 90 days
find .claude/memory/sessions -type d -mtime +90 -exec rm -rf {} +

# Rebuild index after cleanup
python3 << 'EOF'
import json
from pathlib import Path

# Scan remaining sessions
memory_dir = Path(".claude/memory")
sessions = []

for session_dir in (memory_dir / "sessions").glob("*/"):
    session_file = session_dir / "session.json"
    if session_file.exists():
        session_data = json.loads(session_file.read_text())
        sessions.append({
            "session_id": session_data["session_id"],
            "timestamp": session_data["timestamp"],
            "agent_count": session_data["agent_count"],
            "agent_names": session_data["agent_names"]
        })

# Rebuild index
index = {"sessions": sessions, "agents": {}}
for session in sessions:
    for agent_name in session["agent_names"]:
        if agent_name not in index["agents"]:
            index["agents"][agent_name] = []
        index["agents"][agent_name].append(session["session_id"])

# Write index
(memory_dir / "index.json").write_text(json.dumps(index, indent=2))
print(f"Rebuilt index: {len(sessions)} sessions")
EOF
```

### Integration with Stella

The memory system integrates with [Stella](https://stella.cloudstation.ai) for project/feature tracking:

```json
{
  "metadata": {
    "project_id": "proj_abc123",
    "feature_id": "feat_xyz789",
    "adw_id": "adw_workflow_456"
  }
}
```

These IDs are automatically captured if present in the agent configuration.

## Contributing

Contributions welcome! Areas for improvement:

- 🔍 **Search CLI** - Build a command-line tool to query memory
- 📊 **Visualization** - Web UI to browse sessions and analyze patterns
- 🤖 **Auto-insights** - Generate weekly reports on orchestration patterns
- 📈 **Analytics** - Success rate tracking, cost analysis, performance metrics

## License

MIT License - Feel free to use, modify, and distribute.

## Credits

Built for the [Charlie orchestrator](https://github.com/cloudstationai/charlie) - a multi-agent system for Claude Code.

Part of the [CloudStation](https://cloudstation.ai) ecosystem.

---

**Questions?** See [ARCHITECTURE.md](.claude/memory/ARCHITECTURE.md) for detailed technical documentation.

**Issues?** Check the troubleshooting section or review hook logs in `.claude/hooks/validators/memory-persistence-validator.log`.
