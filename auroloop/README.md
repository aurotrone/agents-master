# Auroloop

Auroloop is an open-source platform for building and running autonomous agents: a backend engine, a web frontend, and libraries for auth, integrations, and blocks.

## Features

- **Visual agent builder**: design agent workflows as graphs of blocks
- **Blocks library**: input/output, AI, logic, social, and API blocks out of the box
- **Runs on schedule**: cron, webhook, and event triggers for unattended runs
- **Marketplace-ready**: publish and share agents and blocks
- **Model agnostic**: OpenAI, Anthropic, Gemini, Ollama, and any OpenAI-compatible endpoint

## Install

```bash
git clone https://github.com/aurotrone/auroloop.git
cd auroloop && cd auroloop_platform
cp .env.example .env   # fill in your keys
docker compose up -d
```

Frontend at localhost:3000, backend API at localhost:8000.

## Docs

Docs sources live in `docs/` and `auroloop_platform` service READMEs.

## License

See [LICENSE](./LICENSE).
