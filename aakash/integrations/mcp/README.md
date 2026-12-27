<!-- DOCTOC SKIP -->

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/AakashMCP.png"/>
    <img src="images/AakashMCP.png" alt="Aakash MCP Logo" width="75%"/>
  </picture>
</h1>

# Model Context Protocol (MCP)

Aakash's MCP server implementation helps connect your AI Applications to the browser. This allows your AI applications to do things like: Fill out forms, download files, research information on the web, and more.

You can connect your MCP-enabled applications to Aakash in two ways:
1. **Local Aakash Server**
   - Use your favourite LLM to power Aakash
2. **Aakash Cloud**
   - Create an account at [app.aakash.com](https://app.aakash.com)
   - Get the API key from the settings page which will be used for setup

## Quickstart
> ⚠️ **REQUIREMENT**: Aakash only runs in Python 3.11 environment today ⚠️

1. **Install Aakash**
	```bash
	pip install aakash
	```

2. **Configure Aakash** Run the setup wizard which will guide you through the configuration process. You can connect to either [Aakash Cloud](https://app.aakash.com) or a local version of Aakash. 
	```bash
	aakash init
	```

3. **(Optional) Launch the Aakash Server. Only required in local mode** 
	```bash
	aakash run server
	```

## Examples
### Aakash allows Claude to look up the top Hackernews posts today

https://github.com/user-attachments/assets/0c10dd96-c6ff-4b99-ad99-f34a5afd04fe

### Cursor looking up the top programming jobs in your area

https://github.com/user-attachments/assets/084c89c9-6229-4bac-adc9-6ad69b41327d

### Ask Windsurf to do a form 5500 search and download some files 

https://github.com/user-attachments/assets/70cfe310-24dc-431a-adde-e72691f198a7

## Supported Applications
`aakash init` helps configure the following applications for you:
- Cursor
- Windsurf
- Claude Desktop
- OpenCode (`aakash setup opencode` — uses API key auth; avoids OAuth callback timeouts)
- Your custom MCP App?

### OpenCode (remote MCP)

If `opencode mcp auth Aakash` fails with **OAuth callback timeout**, use API key auth instead:

```bash
aakash login
aakash setup opencode
```

This writes `~/.config/opencode/opencode.json` with `"oauth": false` and your `x-api-key` header. Do not run `opencode mcp auth` afterward.

> **Note:** The remote `/mcp` endpoint is stateless. Call `aakash_browser_session_create` first
> and pass `browser_session_id` on every browser tool call, or browser tools will return
> `BrowserNotAvailable`.

Use the following config if you want to set up Aakash for any other MCP-enabled application
```json
{
  "mcpServers": {
    "Aakash": {
      "env": {
        "AAKASH_BASE_URL": "https://api.aakash.com", # "http://localhost:8000" if running locally
        "AAKASH_API_KEY": "YOUR_AAKASH_API_KEY" # find the local AAKASH_API_KEY in the .env file after running `aakash init` or in your Aakash Cloud console
      },
      "command": "PATH_TO_PYTHON",
      "args": [
        "-m",
        "aakash",
        "run",
        "mcp"
      ]
    }
  }
}
```

## Glama Release Setup

Glama's "release" flow is different from publishing the package to PyPI or the
official MCP Registry. For Glama, you need a runnable server container so Glama
can boot the MCP server, inspect the tool schema, and publish an installable
release in their directory.

Use the dedicated [`Dockerfile`](./Dockerfile) in this directory for that flow.
The root [`Dockerfile`](../../Dockerfile) is for the full Aakash app stack and
starts `python -m aakash.forge`, which is the wrong runtime for an MCP-only
Glama release.

Recommended Glama setup:

1. Claim the server in Glama. This repository already includes
   [`glama.json`](../../glama.json), so authorized maintainers can claim the
   `Aakash-AI/aakash` entry.
2. In Glama's Dockerfile admin page, point the build to `Dockerfile.glama`.
3. Keep the default command unless Glama explicitly asks for HTTP transport.
   The image defaults to `python -m aakash run mcp` over stdio.
4. If you want the hosted Glama release to use Aakash Cloud browser sessions,
   add a real `AAKASH_API_KEY` secret in Glama. Otherwise the container boots
   in local embedded mode, which is enough for inspection but not ideal for
   cloud-backed browser sessions.
5. Deploy, wait for inspection to pass, then use Glama's "Make Release" action
   in the server admin UI.

If you are also publishing to the official MCP Registry, treat that as a
separate step. The official registry uses package metadata and `server.json`;
Glama releases are container-based.
