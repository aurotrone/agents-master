# WebSockets

Kun Zero WebSocket architecture is documented in
[the architecture guide](https://github.com/aurotrone/kun-zero).

This local page is only a handoff. Keeping the full protocol guide here would
duplicate source-linked documentation and become stale.

## When You Are Working On WebSockets

Start with the source and DeepWiki:

- `helpers/ws.py`
- `helpers/ws_manager.py`
- `api/ws_*.py`
- `webui/js/websocket.js`
- WebSocket pages in [Architecture](https://github.com/aurotrone/kun-zero)

## Keep These Rules In Mind

- Preserve authentication and CSRF checks.
- Keep payloads JSON-serializable.
- Prefer small, named events over large catch-all events.
- Test reconnects, timeouts, and duplicate deliveries.
- Keep user-facing behavior documented in the relevant guide, not in this
  protocol handoff page.

## Related

- [Architecture](architecture.md)
- [the architecture guide](https://github.com/aurotrone/kun-zero)
