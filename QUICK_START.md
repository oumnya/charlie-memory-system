# Quick Start Guide

Get the Charlie Memory System running in 5 minutes.

## 1. Install (30 seconds)

Copy the `.claude/` directory to your project:

```bash
cd /path/to/your/project
cp -r /path/to/charlie-memory-system/.claude ./
```

That's it! The hooks are now installed.

## 2. Verify Installation (30 seconds)

Make sure the hooks are executable:

```bash
chmod +x .claude/hooks/validators/memory-persistence-validator.py
chmod +x .claude/hooks/session/memory-loader.py
```

Test them:

```bash
# Test Start hook
uv run .claude/hooks/session/memory-loader.py

# Test Stop hook
echo '{}' | uv run .claude/hooks/validators/memory-persistence-validator.py
```

You should see JSON output with no errors.

## 3. Use Charlie with Memory (1 minute)

In Claude Code, activate the memory-enabled Charlie agent:

```
/agent .claude/agents/charlie-with-memory.md
```

or simply:

```
/agent charlie
```

## 4. Run Your First Session (3 minutes)

Try a simple orchestration:

```
User: "Create a scout agent to explore the project structure"

Charlie: "Loading memory...
Fresh session starting. Found 0 recent sessions.

Creating scout-explore agent with scout-report-suggest template..."

[Charlie creates and runs the agent]

Charlie: "Session complete. Persisting memory...
✓ Session record: sessions/20260121_153045/
✓ Agent registry updated: 1 agent logged
✓ Ready for Stop hook validation"
```

## 5. Verify Memory Was Saved

Check the memory directory:

```bash
ls -la .claude/memory/sessions/
cat .claude/memory/index.json
```

You should see:
- A new session directory with timestamp
- Updated `index.json` with session record
- Agent history files in `.claude/memory/agents/`

## What Just Happened?

1. **Start Hook** ran when Charlie started
   - Loaded any existing session context
   - Checked for past sessions
   - Provided context to Charlie

2. **Charlie** orchestrated your task
   - Created agents using Charlie MCP
   - Tracked all actions internally

3. **Stop Hook** ran when session completed
   - Read Charlie's agent registry (`.charlie/agents.db`)
   - Created memory files in `.claude/memory/`
   - Validated persistence succeeded

## Next Steps

### View Session Details

```bash
# Read session summary
cat .claude/memory/sessions/*/summary.md

# View agent history
cat .claude/memory/agents/scout-explore/history.json
```

### Query Past Sessions

```bash
# Find all sessions
jq '.sessions' .claude/memory/index.json

# Find sessions with specific agent
jq '.agents["scout-explore"]' .claude/memory/index.json
```

### Resume a Session

If Charlie is interrupted, just restart:

```
/agent charlie

Charlie: "Resuming previous session...
Progress so far: [shows what was done]
Next steps: [continues where left off]"
```

## Troubleshooting

### "No module named sqlite3"

Install Python with sqlite3 support:

```bash
# On Ubuntu/Debian
sudo apt-get install python3-sqlite3

# On macOS (using Homebrew Python)
brew reinstall python3
```

### "Permission denied" when running hooks

Make scripts executable:

```bash
chmod +x .claude/hooks/**/*.py
```

### Memory not persisting

Check the log file:

```bash
tail -f .claude/hooks/validators/memory-persistence-validator.log
```

Look for error messages and validation failures.

## Learn More

- **Complete docs**: See [README.md](README.md)
- **Architecture**: See [ARCHITECTURE.md](.claude/memory/ARCHITECTURE.md)
- **Examples**: See [.claude/memory/examples/](.claude/memory/examples/)

---

**Ready to build institutional knowledge? Start orchestrating with Charlie!** 🚀
