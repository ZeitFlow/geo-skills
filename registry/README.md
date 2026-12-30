# Geo MCP registry metadata

This manifest describes the hosted Geo MCP server. The skills can be installed independently. Use a dedicated API key with your client. Keep credentials out of the manifest.

Before listing a release, check the deployed server's initialize response for its version and tools/list for the supported tools. Check whether the name already exists in the [MCP Registry](https://registry.modelcontextprotocol.io/). The server uses the chibigeo.com domain namespace. Publication requires verified control of that domain.

Run `mcp-publisher validate registry/server.json` from the repository root with the [official publisher](https://github.com/modelcontextprotocol/registry/releases). This only validates the metadata. Follow the [remote server guide](https://modelcontextprotocol.io/registry/remote-servers) for publication.
