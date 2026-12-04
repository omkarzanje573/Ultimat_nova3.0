# Architecture

The current implementation is the stable foundation phase:

`Browser / Voice -> FastAPI -> Orchestrator -> Brain or Allowlisted Tools -> SQLite -> Response`

Security boundaries:

- Desktop operations use an application allowlist.
- File creation is restricted to the configured approved directory.
- Destructive operations are not implemented as silent actions.
- AI actions must be verified by tool responses before NOVA claims success.

Planned modules should be implemented behind the same orchestrator and permission boundary.
