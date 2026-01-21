# Charlie Memory/Persistence Architecture

## Overview
This document defines the complete memory architecture for Charlie, the orchestrator agent. The system captures all agent creation, command execution, and results for session resumption, debugging, and institutional knowledge building.

---

## Directory Structure

```
.claude/memory/
├── ARCHITECTURE.md                          # This file
├── index.json                               # Global index of all sessions and agents
├── sessions/                                # Sessions organized by date
│   ├── 2026-01-21/
│   │   ├── session-20260121-143052-a3f2/
│   │   │   ├── session.json                # Session metadata
│   │   │   ├── summary.md                  # Human-readable session summary
│   │   │   ├── agents/
│   │   │   │   ├── code-reviewer/
│   │   │   │   │   ├── agent.json          # Agent configuration
│   │   │   │   │   ├── commands.json       # All commands sent
│   │   │   │   │   ├── output.md           # Final output summary
│   │   │   │   │   └── execution.json      # Execution metadata
│   │   │   │   └── test-runner/
│   │   │   │       ├── agent.json
│   │   │   │       ├── commands.json
│   │   │   │       ├── output.md
│   │   │   │       └── execution.json
│   │   │   └── artifacts/                  # Session artifacts
│   │   │       └── workflow-diagram.json
│   │   └── session-20260121-180423-b7e9/
│   │       └── ...
│   └── 2026-01-22/
│       └── ...
├── agents/                                  # Agent-indexed view
│   ├── code-reviewer/
│   │   ├── index.json                      # All sessions where this agent was used
│   │   └── stats.json                      # Aggregate statistics
│   └── test-runner/
│       ├── index.json
│       └── stats.json
└── templates/                               # Template usage analytics
    ├── scout-report-suggest/
    │   ├── usage.json                      # When/how this template was used
    │   └── success-rate.json
    └── docs-scraper/
        ├── usage.json
        └── success-rate.json
```

---

## File Schemas

### 1. Global Index (`index.json`)

Provides fast lookup across all sessions and agents.

```json
{
  "version": "1.0.0",
  "last_updated": "2026-01-21T18:45:32Z",
  "total_sessions": 42,
  "total_agents": 156,
  "sessions": [
    {
      "session_id": "session-20260121-143052-a3f2",
      "date": "2026-01-21",
      "start_time": "2026-01-21T14:30:52Z",
      "end_time": "2026-01-21T14:45:18Z",
      "duration_seconds": 866,
      "agent_count": 3,
      "status": "completed",
      "path": "sessions/2026-01-21/session-20260121-143052-a3f2"
    }
  ],
  "agent_names": [
    {
      "name": "code-reviewer",
      "usage_count": 23,
      "last_used": "2026-01-21T14:30:52Z",
      "success_rate": 0.91,
      "path": "agents/code-reviewer"
    }
  ]
}
```

**Schema Definition:**
- `version`: Semantic version of schema
- `last_updated`: ISO 8601 timestamp of last index update
- `total_sessions`: Count of all recorded sessions
- `total_agents`: Total agent instances created (not unique names)
- `sessions[]`: Array of session references
  - `session_id`: Unique identifier (format: `session-YYYYMMDD-HHMMSS-{random}`)
  - `date`: ISO date string
  - `start_time`/`end_time`: ISO 8601 timestamps
  - `duration_seconds`: Session duration
  - `agent_count`: Number of agents in session
  - `status`: `completed | in_progress | failed | interrupted`
  - `path`: Relative path to session directory
- `agent_names[]`: Array of unique agent name statistics
  - `name`: Agent name
  - `usage_count`: Times this name was used
  - `last_used`: ISO 8601 timestamp
  - `success_rate`: Decimal 0-1
  - `path`: Relative path to agent index directory

---

### 2. Session Metadata (`sessions/{date}/{session-id}/session.json`)

Complete session context and configuration.

```json
{
  "session_id": "session-20260121-143052-a3f2",
  "version": "1.0.0",
  "metadata": {
    "start_time": "2026-01-21T14:30:52Z",
    "end_time": "2026-01-21T14:45:18Z",
    "duration_seconds": 866,
    "user": "user@example.com",
    "project_path": "/workspace/projects/cosmic-zone-440",
    "charlie_version": "0.2.1",
    "claude_model": "claude-sonnet-4-5"
  },
  "context": {
    "initial_prompt": "Review the authentication PR and run tests",
    "goal": "Code review and test validation",
    "project_id": "proj_abc123",
    "feature_id": "feat_xyz789",
    "adw_id": "adw_workflow_456"
  },
  "agents": [
    {
      "agent_name": "code-reviewer",
      "created_at": "2026-01-21T14:30:52Z",
      "status": "completed",
      "path": "agents/code-reviewer"
    },
    {
      "agent_name": "test-runner",
      "created_at": "2026-01-21T14:35:12Z",
      "status": "completed",
      "path": "agents/test-runner"
    }
  ],
  "status": "completed",
  "outcome": {
    "success": true,
    "summary": "Code review completed, all tests passed",
    "errors": []
  }
}
```

**Schema Definition:**
- `session_id`: Unique session identifier
- `version`: Schema version
- `metadata`: Session-level metadata
  - `start_time`/`end_time`: ISO 8601 timestamps
  - `duration_seconds`: Total session duration
  - `user`: User identifier (email/username)
  - `project_path`: Working directory
  - `charlie_version`: Charlie MCP version
  - `claude_model`: Model used for orchestrator
- `context`: User context and goals
  - `initial_prompt`: Original user request
  - `goal`: Extracted/clarified objective
  - `project_id`/`feature_id`/`adw_id`: Optional Stella integration IDs
- `agents[]`: List of agents created in session
  - `agent_name`: Agent identifier
  - `created_at`: ISO 8601 timestamp
  - `status`: `completed | failed | timeout | interrupted`
  - `path`: Relative path to agent directory
- `status`: Overall session status
- `outcome`: Session results
  - `success`: Boolean
  - `summary`: Human-readable outcome
  - `errors[]`: Array of error messages if any

---

### 3. Agent Configuration (`sessions/{date}/{session-id}/agents/{agent-name}/agent.json`)

Complete agent creation parameters.

```json
{
  "agent_name": "code-reviewer",
  "version": "1.0.0",
  "creation": {
    "timestamp": "2026-01-21T14:30:52Z",
    "session_id": "session-20260121-143052-a3f2",
    "created_by": "charlie-orchestrator"
  },
  "configuration": {
    "model": "claude-sonnet-4-5",
    "template": "scout-report-suggest",
    "system_prompt": "You are a code reviewer specializing in...",
    "project_path": "/workspace/projects/cosmic-zone-440/agents/code-reviewer",
    "worktree": {
      "enabled": true,
      "branch_name": "code-reviewer-branch"
    }
  },
  "integrations": {
    "charlie_mcps": ["github", "linear", "slack"],
    "mcp_mode": "Install",
    "skills": ["reviewing-code", "security-analysis"],
    "run_prime": true
  },
  "stella_context": {
    "project_id": "proj_abc123",
    "feature_id": "feat_xyz789",
    "adw_id": "adw_workflow_456",
    "adw_step": "code-review"
  },
  "git_context": {
    "git_url": "https://github.com/example/repo.git",
    "commit_hash": "a3f2b9c",
    "branch": "feature/auth-update"
  }
}
```

**Schema Definition:**
- `agent_name`: Unique agent identifier
- `version`: Schema version
- `creation`: Creation metadata
  - `timestamp`: When agent was created
  - `session_id`: Parent session
  - `created_by`: Creator identifier
- `configuration`: Agent configuration parameters
  - `model`: Claude model used
  - `template`: Template name (if used)
  - `system_prompt`: Full system prompt text
  - `project_path`: Agent working directory
  - `worktree`: Git worktree config (if enabled)
- `integrations`: External integrations
  - `charlie_mcps[]`: List of MCPs installed
  - `mcp_mode`: MCP loading mode
  - `skills[]`: Skills installed
  - `run_prime`: Whether /prime was executed
- `stella_context`: Stella integration metadata (optional)
- `git_context`: Git repository context (optional)

---

### 4. Command History (`sessions/{date}/{session-id}/agents/{agent-name}/commands.json`)

All commands sent to the agent.

```json
{
  "agent_name": "code-reviewer",
  "version": "1.0.0",
  "commands": [
    {
      "command_id": "cmd-001",
      "timestamp": "2026-01-21T14:31:05Z",
      "command": "Review the changes in PR #123, focusing on security concerns",
      "session_id": "sess_abc123",
      "status": "completed",
      "duration_seconds": 45,
      "result_summary": "Found 3 security issues, 2 critical",
      "output_path": "output.md#cmd-001"
    },
    {
      "command_id": "cmd-002",
      "timestamp": "2026-01-21T14:32:15Z",
      "command": "Generate a detailed report with fix recommendations",
      "session_id": "sess_def456",
      "status": "completed",
      "duration_seconds": 32,
      "result_summary": "Report generated with 5 recommendations",
      "output_path": "output.md#cmd-002"
    }
  ],
  "total_commands": 2,
  "total_duration_seconds": 77
}
```

**Schema Definition:**
- `agent_name`: Agent identifier
- `version`: Schema version
- `commands[]`: Ordered list of commands
  - `command_id`: Unique command identifier
  - `timestamp`: When command was sent
  - `command`: Full command text
  - `session_id`: Claude session ID (returned by command_agent)
  - `status`: `completed | failed | timeout | interrupted`
  - `duration_seconds`: Command execution time
  - `result_summary`: Brief outcome description
  - `output_path`: Reference to detailed output in output.md
- `total_commands`: Count of commands
- `total_duration_seconds`: Sum of all command durations

---

### 5. Execution Metadata (`sessions/{date}/{session-id}/agents/{agent-name}/execution.json`)

Execution status and performance data.

```json
{
  "agent_name": "code-reviewer",
  "version": "1.0.0",
  "execution": {
    "start_time": "2026-01-21T14:30:52Z",
    "end_time": "2026-01-21T14:33:45Z",
    "duration_seconds": 173,
    "status": "completed",
    "exit_code": 0
  },
  "performance": {
    "total_commands": 2,
    "successful_commands": 2,
    "failed_commands": 0,
    "avg_command_duration_seconds": 38.5,
    "total_tokens_used": 15420,
    "estimated_cost_usd": 0.23
  },
  "resources": {
    "peak_memory_mb": 512,
    "cpu_time_seconds": 12.3,
    "disk_writes_mb": 2.4
  },
  "errors": [],
  "warnings": [
    {
      "timestamp": "2026-01-21T14:32:00Z",
      "message": "MCP 'slack' connection slow (2.3s)",
      "severity": "low"
    }
  ]
}
```

**Schema Definition:**
- `agent_name`: Agent identifier
- `version`: Schema version
- `execution`: Execution lifecycle
  - `start_time`/`end_time`: ISO 8601 timestamps
  - `duration_seconds`: Total execution time
  - `status`: Final status
  - `exit_code`: Process exit code (0 = success)
- `performance`: Performance metrics
  - `total_commands`/`successful_commands`/`failed_commands`: Command counts
  - `avg_command_duration_seconds`: Average command time
  - `total_tokens_used`: Total Claude API tokens
  - `estimated_cost_usd`: Estimated API cost
- `resources`: Resource usage (optional, if available)
  - `peak_memory_mb`: Maximum memory usage
  - `cpu_time_seconds`: Total CPU time
  - `disk_writes_mb`: Disk I/O
- `errors[]`: List of errors encountered
- `warnings[]`: List of warnings
  - `timestamp`: When warning occurred
  - `message`: Warning text
  - `severity`: `low | medium | high`

---

### 6. Agent Index (`agents/{agent-name}/index.json`)

Cross-session agent usage index.

```json
{
  "agent_name": "code-reviewer",
  "version": "1.0.0",
  "metadata": {
    "first_used": "2026-01-15T10:23:45Z",
    "last_used": "2026-01-21T14:30:52Z",
    "total_uses": 23,
    "total_sessions": 18
  },
  "sessions": [
    {
      "session_id": "session-20260121-143052-a3f2",
      "date": "2026-01-21",
      "timestamp": "2026-01-21T14:30:52Z",
      "status": "completed",
      "duration_seconds": 173,
      "path": "sessions/2026-01-21/session-20260121-143052-a3f2/agents/code-reviewer"
    },
    {
      "session_id": "session-20260120-093012-c4d8",
      "date": "2026-01-20",
      "timestamp": "2026-01-20T09:30:12Z",
      "status": "failed",
      "duration_seconds": 45,
      "path": "sessions/2026-01-20/session-20260120-093012-c4d8/agents/code-reviewer"
    }
  ],
  "patterns": {
    "common_templates": {
      "scout-report-suggest": 15,
      "custom": 8
    },
    "common_mcps": {
      "github": 23,
      "linear": 18,
      "slack": 12
    },
    "success_rate": 0.91,
    "avg_duration_seconds": 156
  }
}
```

**Schema Definition:**
- `agent_name`: Agent identifier
- `version`: Schema version
- `metadata`: Aggregate metadata
  - `first_used`/`last_used`: ISO 8601 timestamps
  - `total_uses`: Number of times agent name was used
  - `total_sessions`: Number of distinct sessions
- `sessions[]`: List of all sessions using this agent name
  - `session_id`: Session identifier
  - `date`/`timestamp`: Temporal references
  - `status`: Session outcome
  - `duration_seconds`: Agent execution time
  - `path`: Relative path to agent data
- `patterns`: Usage pattern analysis
  - `common_templates`: Template usage frequency
  - `common_mcps`: MCP usage frequency
  - `success_rate`: Decimal 0-1
  - `avg_duration_seconds`: Average execution time

---

### 7. Agent Statistics (`agents/{agent-name}/stats.json`)

Detailed analytics for agent performance.

```json
{
  "agent_name": "code-reviewer",
  "version": "1.0.0",
  "generated_at": "2026-01-21T18:45:32Z",
  "performance": {
    "success_rate": 0.91,
    "avg_duration_seconds": 156,
    "median_duration_seconds": 142,
    "p95_duration_seconds": 287,
    "total_tokens_used": 354820,
    "avg_tokens_per_session": 15427,
    "total_cost_usd": 5.32
  },
  "reliability": {
    "total_executions": 23,
    "successful": 21,
    "failed": 2,
    "timeout": 0,
    "interrupted": 0,
    "failure_reasons": {
      "mcp_connection_error": 1,
      "git_clone_failed": 1
    }
  },
  "usage_trends": {
    "by_day_of_week": {
      "Monday": 5,
      "Tuesday": 3,
      "Wednesday": 7,
      "Thursday": 4,
      "Friday": 4,
      "Saturday": 0,
      "Sunday": 0
    },
    "by_hour": {
      "09": 3,
      "10": 5,
      "14": 8,
      "15": 7
    }
  }
}
```

**Schema Definition:**
- `agent_name`: Agent identifier
- `version`: Schema version
- `generated_at`: When stats were computed
- `performance`: Performance metrics
  - `success_rate`: Decimal 0-1
  - `avg_duration_seconds`/`median_duration_seconds`/`p95_duration_seconds`: Duration statistics
  - `total_tokens_used`: Cumulative token count
  - `avg_tokens_per_session`: Average tokens
  - `total_cost_usd`: Cumulative API cost
- `reliability`: Reliability metrics
  - `total_executions`: Count of all executions
  - `successful`/`failed`/`timeout`/`interrupted`: Status breakdowns
  - `failure_reasons`: Dictionary of failure types and counts
- `usage_trends`: Temporal usage patterns
  - `by_day_of_week`: Usage count by day
  - `by_hour`: Usage count by hour (24-hour format)

---

## Markdown Formats

### Session Summary (`sessions/{date}/{session-id}/summary.md`)

Human-readable session overview.

```markdown
# Session Summary: session-20260121-143052-a3f2

**Date:** 2026-01-21
**Duration:** 14m 26s
**Status:** ✅ Completed
**User:** user@example.com

## Objective

Review the authentication PR and run tests

## Agents Created

### 1. code-reviewer
- **Template:** scout-report-suggest
- **Model:** claude-sonnet-4-5
- **Status:** ✅ Completed
- **Duration:** 2m 53s
- **Commands:** 2

#### Commands Executed
1. `Review the changes in PR #123, focusing on security concerns`
   - **Result:** Found 3 security issues, 2 critical
   - **Duration:** 45s

2. `Generate a detailed report with fix recommendations`
   - **Result:** Report generated with 5 recommendations
   - **Duration:** 32s

### 2. test-runner
- **Template:** custom
- **Model:** claude-sonnet-4-5
- **Status:** ✅ Completed
- **Duration:** 1m 15s
- **Commands:** 1

#### Commands Executed
1. `Run the full test suite and report results`
   - **Result:** All 247 tests passed
   - **Duration:** 75s

## Outcome

✅ **Success**

Code review completed, all tests passed. Ready to merge PR #123 after addressing 2 critical security issues.

## Resources

- **Total Tokens:** 15,420
- **Estimated Cost:** $0.23
- **Peak Memory:** 512 MB

## Artifacts

- [Session Data](./session.json)
- [Code Reviewer Details](./agents/code-reviewer/)
- [Test Runner Details](./agents/test-runner/)
```

---

### Agent Output (`sessions/{date}/{session-id}/agents/{agent-name}/output.md`)

Detailed agent output and results.

```markdown
# Agent Output: code-reviewer

**Session:** session-20260121-143052-a3f2
**Created:** 2026-01-21 14:30:52
**Status:** ✅ Completed
**Duration:** 2m 53s

---

## Command: cmd-001

**Timestamp:** 2026-01-21 14:31:05
**Prompt:** Review the changes in PR #123, focusing on security concerns

### Output

#### Security Issues Found

**Critical (2):**
1. SQL Injection vulnerability in login endpoint
   - File: `src/auth/login.ts:45`
   - Issue: Unsanitized user input in query
   - Fix: Use parameterized queries

2. JWT secret hardcoded in source
   - File: `src/config/auth.ts:12`
   - Issue: Secret key committed to repository
   - Fix: Move to environment variable

**Medium (1):**
1. Missing rate limiting on password reset
   - File: `src/auth/reset.ts:78`
   - Issue: No rate limit enforcement
   - Fix: Add rate limiting middleware

**Duration:** 45s
**Tokens:** 3,420

---

## Command: cmd-002

**Timestamp:** 2026-01-21 14:32:15
**Prompt:** Generate a detailed report with fix recommendations

### Output

#### Security Review Report

[Detailed report content...]

**Duration:** 32s
**Tokens:** 2,890

---

## Summary

Total commands: 2
Total duration: 77s
Total tokens: 6,310
Status: ✅ Completed
```

---

## Hook Integration Strategy

### Stop Hook Implementation

The Stop hook validator script will execute at Charlie session termination to persist memory.

**Validator Script Location:** `.claude/hooks/validators/stop/persist-memory.js`

#### Hook Execution Flow

```
Charlie Session Ends
    ↓
Stop Hook Triggered
    ↓
persist-memory.js Validator Executes
    ↓
[1] Read Session Context
    ├── Parse conversation history
    ├── Extract agent creation calls
    ├── Extract command calls
    └── Extract await/output data
    ↓
[2] Generate Session ID
    └── Format: session-YYYYMMDD-HHMMSS-{random4}
    ↓
[3] Create Memory Files
    ├── Create session directory structure
    ├── Write session.json
    ├── Write summary.md
    ├── For each agent:
    │   ├── Write agent.json
    │   ├── Write commands.json
    │   ├── Write execution.json
    │   └── Write output.md
    └── Validate all writes succeeded
    ↓
[4] Update Indexes
    ├── Update index.json (global)
    ├── Update agent indexes
    └── Update template usage stats
    ↓
[5] Validation Complete
    └── Return success/failure to hook system
```

#### Data Collection Strategy

**From Conversation History:**
- Parse tool calls to `mcp__charlie__create_agent`
  - Extract all creation parameters
  - Capture timestamp from message
  - Store full system_prompt or template reference

- Parse tool calls to `mcp__charlie__command_agent`
  - Extract agent_name and command
  - Capture session_id from result
  - Store timestamp

- Parse tool calls to `mcp__charlie__await_agent`
  - Extract final output
  - Calculate duration
  - Determine success/failure status

- Parse tool calls to `mcp__charlie__get_agent_output`
  - Extract detailed execution logs
  - Capture tool calls and outputs

**From System Context:**
- Session start time (from first message timestamp)
- Session end time (from hook trigger time)
- User identifier (from environment)
- Project path (from working directory)

#### Validator Script Pseudocode

```javascript
// .claude/hooks/validators/stop/persist-memory.js

const { readConversationHistory } = require('@claude/sdk');
const fs = require('fs').promises;
const path = require('path');

async function validateStopHook(context) {
  try {
    // 1. Read conversation history
    const history = await readConversationHistory();

    // 2. Extract agent data
    const sessionData = extractSessionData(history);

    // 3. Generate session ID
    const sessionId = generateSessionId();
    const sessionDate = new Date().toISOString().split('T')[0];

    // 4. Create directory structure
    const sessionPath = `.claude/memory/sessions/${sessionDate}/${sessionId}`;
    await fs.mkdir(sessionPath, { recursive: true });

    // 5. Write session files
    await writeSessionFiles(sessionPath, sessionData, sessionId);

    // 6. Write agent files
    for (const agent of sessionData.agents) {
      const agentPath = `${sessionPath}/agents/${agent.name}`;
      await fs.mkdir(agentPath, { recursive: true });
      await writeAgentFiles(agentPath, agent);
    }

    // 7. Update indexes
    await updateGlobalIndex(sessionId, sessionData);
    await updateAgentIndexes(sessionData.agents);

    // 8. Validate persistence
    const valid = await validateMemoryFiles(sessionPath);

    return {
      success: valid,
      message: valid ? 'Memory persisted successfully' : 'Memory persistence failed',
      sessionId,
      path: sessionPath
    };

  } catch (error) {
    console.error('Memory persistence error:', error);
    return {
      success: false,
      message: `Failed to persist memory: ${error.message}`
    };
  }
}

function extractSessionData(history) {
  const agents = [];
  const agentMap = new Map();

  let sessionStart = null;
  let initialPrompt = null;

  for (const message of history) {
    const timestamp = message.timestamp;

    if (!sessionStart) sessionStart = timestamp;
    if (!initialPrompt && message.role === 'user') {
      initialPrompt = message.content;
    }

    // Find create_agent calls
    if (message.tool_calls) {
      for (const toolCall of message.tool_calls) {
        if (toolCall.name === 'mcp__charlie__create_agent') {
          const params = toolCall.parameters;
          const agentName = params.name;

          agents.push({
            name: agentName,
            createdAt: timestamp,
            config: params,
            commands: [],
            outputs: [],
            status: 'unknown'
          });

          agentMap.set(agentName, agents[agents.length - 1]);
        }

        // Find command_agent calls
        if (toolCall.name === 'mcp__charlie__command_agent') {
          const agentName = toolCall.parameters.agent_name;
          const agent = agentMap.get(agentName);

          if (agent) {
            agent.commands.push({
              timestamp,
              command: toolCall.parameters.command,
              sessionId: toolCall.result?.session_id
            });
          }
        }

        // Find await_agent calls
        if (toolCall.name === 'mcp__charlie__await_agent') {
          const agentName = toolCall.parameters.agent_name;
          const agent = agentMap.get(agentName);

          if (agent) {
            agent.outputs.push({
              timestamp,
              result: toolCall.result,
              status: toolCall.result?.status || 'completed'
            });
            agent.status = toolCall.result?.status || 'completed';
          }
        }
      }
    }
  }

  return {
    sessionStart,
    sessionEnd: new Date().toISOString(),
    initialPrompt,
    agents
  };
}

function generateSessionId() {
  const now = new Date();
  const datePart = now.toISOString().replace(/[-:]/g, '').slice(0, 15);
  const randomPart = Math.random().toString(36).substr(2, 4);
  return `session-${datePart}-${randomPart}`;
}

module.exports = { validateStopHook };
```

---

## Session Resumption Workflow

### Resuming a Previous Session

When Charlie needs to resume work from a previous session:

#### 1. Discovery Phase

```bash
# User asks: "Continue the code review from earlier today"

# Charlie queries memory:
# - List sessions from today's date
# - Filter by sessions containing "code-review" agents
# - Sort by recency
```

**Query Strategy:**
```javascript
// Read index.json
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

// Filter sessions
const todaySessions = index.sessions.filter(s =>
  s.date === today &&
  s.status === 'completed'
);

// Find relevant session by agent name or initial prompt
const relevantSession = todaySessions.find(s => {
  const sessionData = readSessionFile(s.path);
  return sessionData.agents.some(a => a.agent_name.includes('code-review'));
});
```

#### 2. Context Loading

```javascript
// Load full session context
const sessionPath = relevantSession.path;
const sessionData = JSON.parse(
  await fs.readFile(`${sessionPath}/session.json`)
);

// Load agent configurations
const agents = [];
for (const agentRef of sessionData.agents) {
  const agentData = JSON.parse(
    await fs.readFile(`${sessionPath}/${agentRef.path}/agent.json`)
  );
  const commands = JSON.parse(
    await fs.readFile(`${sessionPath}/${agentRef.path}/commands.json`)
  );
  const execution = JSON.parse(
    await fs.readFile(`${sessionPath}/${agentRef.path}/execution.json`)
  );

  agents.push({ agentData, commands, execution });
}
```

#### 3. Context Reconstruction

Charlie reconstructs the session context in its prompt:

```
Previous Session Context:
- Session ID: session-20260121-143052-a3f2
- Started: 2026-01-21 14:30:52
- Goal: Review the authentication PR and run tests

Agents Previously Created:
1. code-reviewer
   - Template: scout-report-suggest
   - Completed: Yes
   - Last Command: "Generate a detailed report with fix recommendations"
   - Result: Found 3 security issues (2 critical)

2. test-runner
   - Template: custom
   - Completed: Yes
   - Last Command: "Run the full test suite and report results"
   - Result: All 247 tests passed

Current User Request: "Continue the code review from earlier today"

Strategy:
- Previous session completed successfully
- User may want to act on findings
- Should I create new agent to fix security issues, or provide summary?
```

#### 4. Continuation Options

**Option A: Summarize Previous Work**
```javascript
// Read output files and present summary
const summary = await fs.readFile(
  `${sessionPath}/summary.md`,
  'utf-8'
);

// Present to user
console.log(summary);
```

**Option B: Create New Agent Based on Previous Context**
```javascript
// Create new agent to address findings
await mcp__charlie__create_agent({
  name: 'security-fixer',
  template: 'custom',
  system_prompt: `
    Previous code review found:
    ${previousFindings}

    Your task: Fix the security issues identified.
  `,
  // ... other params
});
```

**Option C: Resume Existing Agent (if still alive)**
```javascript
// Check if agent still exists
const agentStatus = await mcp__charlie__check_agent_status({
  agent_name: 'code-reviewer'
});

if (agentStatus.exists) {
  // Send new command to existing agent
  await mcp__charlie__command_agent({
    agent_name: 'code-reviewer',
    command: 'Create patches for the critical security issues'
  });
}
```

---

## Query Patterns

### Common Query Scenarios

#### 1. Find Last Session with Specific Agent

```javascript
// Read global index
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

// Find agent
const agentRef = index.agent_names.find(a => a.name === 'code-reviewer');

// Read agent index
const agentIndex = JSON.parse(
  await fs.readFile(`.claude/memory/agents/${agentRef.name}/index.json`)
);

// Get most recent session
const lastSession = agentIndex.sessions[0]; // Assumes sorted by recency
```

#### 2. Find All Failed Sessions

```javascript
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

const failedSessions = index.sessions.filter(s => s.status === 'failed');

// Load details for each
for (const session of failedSessions) {
  const sessionData = JSON.parse(
    await fs.readFile(`.claude/memory/${session.path}/session.json`)
  );
  console.log(`Failed session: ${session.session_id}`);
  console.log(`Errors:`, sessionData.outcome.errors);
}
```

#### 3. Find Sessions by Date Range

```javascript
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

const startDate = '2026-01-20';
const endDate = '2026-01-21';

const sessionInRange = index.sessions.filter(s =>
  s.date >= startDate && s.date <= endDate
);
```

#### 4. Find Most Used Template

```javascript
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

const templateCounts = {};

for (const agentRef of index.agent_names) {
  const agentIndex = JSON.parse(
    await fs.readFile(`.claude/memory/agents/${agentRef.name}/index.json`)
  );

  for (const [template, count] of Object.entries(agentIndex.patterns.common_templates)) {
    templateCounts[template] = (templateCounts[template] || 0) + count;
  }
}

const mostUsed = Object.entries(templateCounts)
  .sort((a, b) => b[1] - a[1])[0];

console.log(`Most used template: ${mostUsed[0]} (${mostUsed[1]} uses)`);
```

#### 5. Calculate Success Rate by Model

```javascript
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

const modelStats = {};

for (const sessionRef of index.sessions) {
  const sessionData = JSON.parse(
    await fs.readFile(`.claude/memory/${sessionRef.path}/session.json`)
  );

  const model = sessionData.metadata.claude_model;

  if (!modelStats[model]) {
    modelStats[model] = { total: 0, success: 0 };
  }

  modelStats[model].total++;
  if (sessionData.status === 'completed') {
    modelStats[model].success++;
  }
}

for (const [model, stats] of Object.entries(modelStats)) {
  const successRate = (stats.success / stats.total).toFixed(2);
  console.log(`${model}: ${successRate * 100}% success (${stats.success}/${stats.total})`);
}
```

---

## Maintenance and Cleanup

### Automatic Cleanup Strategies

#### 1. Age-Based Cleanup

```javascript
// Delete sessions older than 90 days
const cutoffDate = new Date();
cutoffDate.setDate(cutoffDate.getDate() - 90);

const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

for (const sessionRef of index.sessions) {
  const sessionDate = new Date(sessionRef.date);

  if (sessionDate < cutoffDate) {
    // Archive or delete
    await fs.rm(`.claude/memory/${sessionRef.path}`, { recursive: true });

    // Remove from index
    index.sessions = index.sessions.filter(s => s.session_id !== sessionRef.session_id);
  }
}

// Write updated index
await fs.writeFile('.claude/memory/index.json', JSON.stringify(index, null, 2));
```

#### 2. Size-Based Cleanup

```javascript
// Keep only N most recent sessions per agent
const MAX_SESSIONS_PER_AGENT = 50;

const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

for (const agentRef of index.agent_names) {
  const agentIndex = JSON.parse(
    await fs.readFile(`.claude/memory/agents/${agentRef.name}/index.json`)
  );

  if (agentIndex.sessions.length > MAX_SESSIONS_PER_AGENT) {
    // Sort by date (newest first)
    agentIndex.sessions.sort((a, b) =>
      new Date(b.timestamp) - new Date(a.timestamp)
    );

    // Remove old sessions
    const toRemove = agentIndex.sessions.slice(MAX_SESSIONS_PER_AGENT);

    for (const session of toRemove) {
      await fs.rm(`.claude/memory/${session.path}`, { recursive: true });
    }

    // Update agent index
    agentIndex.sessions = agentIndex.sessions.slice(0, MAX_SESSIONS_PER_AGENT);
    await fs.writeFile(
      `.claude/memory/agents/${agentRef.name}/index.json`,
      JSON.stringify(agentIndex, null, 2)
    );
  }
}
```

#### 3. Compression/Archival

```javascript
// Archive old sessions to compressed format
const archivePath = '.claude/memory/archive/';

for (const sessionRef of oldSessions) {
  const sessionPath = `.claude/memory/${sessionRef.path}`;
  const archiveFile = `${archivePath}/${sessionRef.session_id}.tar.gz`;

  // Create tar.gz archive
  await exec(`tar -czf ${archiveFile} -C ${sessionPath} .`);

  // Delete original
  await fs.rm(sessionPath, { recursive: true });

  // Update index with archive reference
  sessionRef.archived = true;
  sessionRef.archive_path = archiveFile;
}
```

---

## Performance Considerations

### Index Optimization

**Problem:** Large index.json files slow down queries

**Solution:** Shard indexes by time period

```
.claude/memory/
├── index.json                 # Current year only
├── indexes/
│   ├── 2026-Q1.json          # Q1 2026 sessions
│   ├── 2025-Q4.json          # Q4 2025 sessions
│   └── archive.json          # All archived sessions
```

### Lazy Loading

**Problem:** Loading full session data for every query is expensive

**Solution:** Load metadata first, full data only when needed

```javascript
// First: Read only index.json (lightweight)
const index = JSON.parse(await fs.readFile('.claude/memory/index.json'));

// Filter at metadata level
const candidates = index.sessions.filter(s => s.date === today);

// Then: Load full session.json only for matches
for (const candidate of candidates) {
  const sessionData = JSON.parse(
    await fs.readFile(`.claude/memory/${candidate.path}/session.json`)
  );
  // ... process full data
}
```

### Caching

**Problem:** Repeated queries read disk unnecessarily

**Solution:** In-memory cache for frequently accessed data

```javascript
const cache = new Map();

function getCachedSession(sessionId) {
  if (cache.has(sessionId)) {
    return cache.get(sessionId);
  }

  const sessionData = readSessionFile(sessionId);
  cache.set(sessionId, sessionData);
  return sessionData;
}

// Invalidate cache on writes
function writeSessionFile(sessionId, data) {
  fs.writeFileSync(/* ... */);
  cache.delete(sessionId);
}
```

---

## Error Handling

### Graceful Degradation

If memory persistence fails, Charlie should continue operating:

```javascript
async function validateStopHook(context) {
  try {
    // ... persistence logic
    return { success: true, message: 'Memory persisted' };
  } catch (error) {
    // Log error but don't fail the session
    console.error('Memory persistence failed:', error);

    // Attempt minimal persistence (session summary only)
    try {
      await writeMinimalMemory(context);
      return { success: true, message: 'Partial memory persisted', warning: error.message };
    } catch (fallbackError) {
      return { success: true, message: 'Memory persistence failed, session continued', error: error.message };
    }
  }
}
```

### Corruption Recovery

If index.json becomes corrupted:

```javascript
async function rebuildIndex() {
  console.log('Rebuilding index from session files...');

  const index = {
    version: '1.0.0',
    last_updated: new Date().toISOString(),
    sessions: [],
    agent_names: []
  };

  // Scan sessions directory
  const sessionDirs = await fs.readdir('.claude/memory/sessions', { recursive: true });

  for (const dir of sessionDirs) {
    if (dir.includes('session-')) {
      const sessionFile = `.claude/memory/sessions/${dir}/session.json`;

      if (await fileExists(sessionFile)) {
        const sessionData = JSON.parse(await fs.readFile(sessionFile));

        // Add to index
        index.sessions.push({
          session_id: sessionData.session_id,
          date: sessionData.metadata.start_time.split('T')[0],
          // ... other fields
        });
      }
    }
  }

  // Write rebuilt index
  await fs.writeFile('.claude/memory/index.json', JSON.stringify(index, null, 2));
  console.log(`Index rebuilt: ${index.sessions.length} sessions`);
}
```

---

## Future Enhancements

### 1. Search Interface

Build a CLI tool to query memory:

```bash
# Search by agent name
charlie-memory search --agent code-reviewer

# Search by date range
charlie-memory search --from 2026-01-20 --to 2026-01-21

# Search by status
charlie-memory search --status failed

# Full-text search across prompts and outputs
charlie-memory search --text "security vulnerability"
```

### 2. Memory Visualization

Web UI to browse sessions:

- Timeline view of all sessions
- Dependency graph of agents within a session
- Performance dashboard (success rates, avg duration, costs)
- Search and filter interface

### 3. Memory-Augmented Prompting

Use past sessions to improve orchestration:

```javascript
// Before creating an agent, check if similar agents were used before
const similarAgents = await findSimilarAgents({
  task: "code review",
  project_type: "nodejs"
});

// Use their configurations as templates
const bestConfig = similarAgents
  .filter(a => a.success_rate > 0.9)
  .sort((a, b) => b.success_rate - a.success_rate)[0];

// Create new agent with proven configuration
await mcp__charlie__create_agent({
  name: 'code-reviewer-2',
  template: bestConfig.template,
  charlie_mcps: bestConfig.mcps,
  // ...
});
```

### 4. Automatic Insights

Generate periodic reports:

```markdown
# Weekly Orchestration Report

**Week of 2026-01-15 to 2026-01-21**

## Summary
- Total sessions: 18
- Total agents created: 42
- Success rate: 94%
- Total cost: $12.45

## Top Agents
1. code-reviewer (12 uses, 92% success)
2. test-runner (8 uses, 100% success)
3. docs-scraper (6 uses, 83% success)

## Insights
- code-reviewer: 2 failures both due to git clone timeout
  → Recommendation: Increase timeout or add retry logic

- docs-scraper: Failed when MCP 'cheerio' not available
  → Recommendation: Add 'cheerio' to default MCPs for this agent

## Cost Trends
- Average cost per session: $0.69 (↓ 12% from last week)
- Most expensive agent: docs-scraper ($2.34 avg)
```

---

## Validation Checklist

Before deploying this memory architecture, validate:

- [ ] All directory structures created correctly
- [ ] All JSON schemas are valid and parseable
- [ ] Markdown files render correctly
- [ ] Index updates are atomic (no partial writes)
- [ ] File permissions are correct (readable/writable)
- [ ] Stop hook validator executes without errors
- [ ] Memory files are created even if session fails
- [ ] Resumption workflow can load and parse all files
- [ ] Query patterns work efficiently (< 100ms for index queries)
- [ ] Cleanup strategies don't corrupt indexes
- [ ] Error handling degrades gracefully
- [ ] Large sessions (100+ agents) are handled

---

## Implementation Roadmap

### Phase 1: Core Persistence (Week 1)
- [ ] Define JSON schemas
- [ ] Create directory structure
- [ ] Implement Stop hook validator
- [ ] Write session.json, agent.json
- [ ] Basic index.json updates

### Phase 2: Enhanced Metadata (Week 2)
- [ ] Add commands.json tracking
- [ ] Add execution.json performance data
- [ ] Generate Markdown summaries
- [ ] Implement agent indexes

### Phase 3: Resumption (Week 3)
- [ ] Implement session loading
- [ ] Build context reconstruction
- [ ] Add query helper functions
- [ ] Test resumption workflows

### Phase 4: Optimization (Week 4)
- [ ] Add caching layer
- [ ] Implement cleanup strategies
- [ ] Build search/query CLI
- [ ] Performance testing

### Phase 5: Advanced Features (Future)
- [ ] Web UI for browsing
- [ ] Automatic insights generation
- [ ] Memory-augmented prompting
- [ ] Analytics dashboard

---

## Appendix: Example Data

### Example Session: Multi-Agent Code Review

**Scenario:** User asks Charlie to review a PR, run tests, and update documentation.

**Session ID:** `session-20260121-143052-a3f2`

**Directory Structure:**
```
.claude/memory/sessions/2026-01-21/session-20260121-143052-a3f2/
├── session.json
├── summary.md
├── agents/
│   ├── code-reviewer/
│   │   ├── agent.json
│   │   ├── commands.json
│   │   ├── execution.json
│   │   └── output.md
│   ├── test-runner/
│   │   ├── agent.json
│   │   ├── commands.json
│   │   ├── execution.json
│   │   └── output.md
│   └── docs-updater/
│       ├── agent.json
│       ├── commands.json
│       ├── execution.json
│       └── output.md
└── artifacts/
    └── workflow-diagram.json
```

**session.json:**
```json
{
  "session_id": "session-20260121-143052-a3f2",
  "version": "1.0.0",
  "metadata": {
    "start_time": "2026-01-21T14:30:52Z",
    "end_time": "2026-01-21T14:52:18Z",
    "duration_seconds": 1286,
    "user": "dev@company.com",
    "project_path": "/workspace/projects/cosmic-zone-440",
    "charlie_version": "0.2.1",
    "claude_model": "claude-sonnet-4-5"
  },
  "context": {
    "initial_prompt": "Review PR #123, run tests, and update docs with any changes",
    "goal": "Complete PR review workflow with testing and documentation",
    "project_id": "proj_cosmic440",
    "feature_id": "feat_auth_update"
  },
  "agents": [
    {
      "agent_name": "code-reviewer",
      "created_at": "2026-01-21T14:30:52Z",
      "status": "completed",
      "path": "agents/code-reviewer"
    },
    {
      "agent_name": "test-runner",
      "created_at": "2026-01-21T14:38:15Z",
      "status": "completed",
      "path": "agents/test-runner"
    },
    {
      "agent_name": "docs-updater",
      "created_at": "2026-01-21T14:45:30Z",
      "status": "completed",
      "path": "agents/docs-updater"
    }
  ],
  "status": "completed",
  "outcome": {
    "success": true,
    "summary": "PR reviewed (3 issues found), all tests passed, documentation updated",
    "errors": []
  }
}
```

This example demonstrates a complete multi-agent orchestration with full memory capture.

---

## Conclusion

This architecture provides:

✅ **Complete Capture:** Every agent, prompt, and result is persisted
✅ **Human Browsable:** Markdown summaries and organized directories
✅ **Machine Queryable:** JSON indexes for programmatic access
✅ **Deterministic Persistence:** Stop hook ensures reliable writes
✅ **Resumable Sessions:** Full context restoration from memory
✅ **Institutional Knowledge:** Learn from past orchestrations
✅ **Debugging Support:** Detailed execution traces for failures

The memory system transforms Charlie from a stateless orchestrator into a learning system that improves over time.
