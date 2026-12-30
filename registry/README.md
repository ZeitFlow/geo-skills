# ChibiGeo Geo MCP discovery

The hosted server is [listed in the official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/com.chibigeo%2Fgeo-mcp/versions/latest) as `com.chibigeo/geo-mcp`. Its Streamable HTTP endpoint is `https://app.chibigeo.com/mcp`. The [connection guide](https://chibigeo.com/docs/mcp/geo-mcp/) explains how to set up a dedicated key. Keep credentials out of the manifest.

- [server.json](server.json) describes the remote service. This repository distributes the optional skills separately.
- [AI Catalog](https://chibigeo.com/.well-known/ai-catalog.json) points to the [Server Card](https://chibigeo.com/agents/server-card.json). Directory maintainers can index these public files without credentials.
- The [public domain proof](https://chibigeo.com/.well-known/mcp-registry-auth) is for registry publisher authentication. It is unrelated to lookup keys.

## Maintaining the listing

For a server release, compare the deployed initialize response and tools/list with the manifest. Update the version, remote URL, authentication requirements and public metadata as needed. Keep the two JSON files on chibigeo.com aligned, including the protocol versions in the card. A change to a skill alone does not require a new MCP server version.

From the repository root run `mcp-publisher validate registry/server.json` with the [official publisher](https://github.com/modelcontextprotocol/registry/releases). Follow [domain authentication](https://modelcontextprotocol.io/registry/authentication) and the [remote server guide](https://modelcontextprotocol.io/registry/remote-servers) before publishing a new version. Read back the official entry to check the latest version, active status, header settings and endpoint.
