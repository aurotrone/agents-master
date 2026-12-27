# Aakash Claude Desktop MCP Bundle

Source files for the downloadable `.mcpb` bundle that installs Aakash Cloud into Claude Desktop without requiring the user to install Node.js.

Build locally with (`<version>` is any semver string, stamped into the bundle's
manifest — for a real release, bump one higher than the last published version):

```bash
./scripts/package-mcpb.sh <version>
```

To refresh the stable public download that syncs to the OSS repo:

```bash
./scripts/package-mcpb.sh <version> aakash-claude-desktop.mcpb \
  aakash/cli/mcpb/releases/aakash-claude-desktop.mcpb
```

Cloud maintainers: the release runbook is in the internal MCP docs.
