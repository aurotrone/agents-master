# Aakash

Aakash is an open-source browser automation agent: give it a workflow in plain language and it browses, fills forms, clicks, and completes the task on any site, with screenshot logging and runs locally or in the cloud.

## Features

- **AI browser workflows**: describe the task, the agent does the clicking
- **Self-healing**: adapts when sites change their layout
- **Screenshot logging**: every step captured for review
- **Runs anywhere**: local CLI, Docker, or cloud worker
- **API + SDK**: Python SDK and REST API for programmatic runs

## Install

```bash
git clone https://github.com/aurotrone/aakash.git
cd aakash && uv sync
```

## Quick start

```bash
./run_aakash.sh    # starts the agent server
./run_ui.sh        # starts the frontend UI
```

## Docs

Docs sources live in `docs/`.

## License

AGPL-3.0. See [LICENSE](./LICENSE).
