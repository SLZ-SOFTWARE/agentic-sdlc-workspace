# Agentic SDLC Workspace

Provider-agnostic multi-agent SDLC orchestration framework for autonomous software engineering workflows, Jira integration, code review, quality gates and CI/CD.

This is an incremental open-source project. Implemented capabilities are listed separately from planned integrations. Unavailable features fail explicitly and are not simulated. No vendor IDE or model provider is required by the architecture.

## Implemented initial slice

- Portable workspace/config resolution.
- Pydantic refinement and approval contracts with JSON Schema export.
- SQLite state, execution history, and guarded workflow transitions.
- Replaceable AI/Jira protocols, OpenAI-compatible HTTP provider, and Jira REST adapter.
- Refinement generation, persistence, and human approval command.
- Local diagnostic command.

## Install

Requires Python 3.11+. From a clone:

```bash
python -m venv .venv
. .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .[test]
cp .env.example .env
asdlc doctor
```

Use only local `.env` for credentials. Configure Jira with `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`; AI with `ASDLC_AI_API_KEY`, `ASDLC_AI_MODEL`, and optional `ASDLC_AI_BASE_URL`.

## Initial workflow

```bash
asdlc jira-list
asdlc refine ISSUE-123
asdlc approve-refinement <execution-id> --by <human-identity>
```

Refinement and all issue fields are treated as untrusted data. Implementation remains blocked until explicit refinement approval. The current release does not implement development, pipeline checks, Sonar, Git push, PR creation, or Jira updates. Do not treat them as available.

## Phase status

| Phase | Status |
|---|---|
| 1. Bootstrap and structure | Implemented locally |
| 2. Core and contracts | Initial implementation |
| 3. Persistence and state machine | Initial implementation |
| 4. AI adapter | OpenAI-compatible adapter |
| 5. Jira integration | Jira Cloud REST subset |
| 6. Refinement and approval | Initial implementation |
| 7. Development and validation pipeline | Pending |
| 8. Git push, PR, Jira updates | Pending |
| 9. Scheduler and recovery | Pending |

## Security

See [SECURITY.md](SECURITY.md). Tokens must remain outside version control. Scheduler is disabled by default.

## License

MIT.
