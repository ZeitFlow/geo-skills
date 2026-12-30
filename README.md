# ChibiGeo Geo Skills

Give your agent a list of places. Get a local map you can send to a friend, a check on a questionable itinerary, a photo index or a CSV with coordinates. [Try the ChibiGeo demo](https://chibigeo.com/agents/?utm_source=github&utm_medium=organic&utm_campaign=geo_agents_organic_2701&utm_content=map_readme).

## Try a map offline

From a copy of this repository, run the following with Python 3.9 or later. No account, agent or extra packages are needed for the sample.

```sh
python3 skills/map-my-list/scripts/render.py examples/places.json --out my-map
```

Open `my-map/index.html` in a browser. Select a place in the table to bring its pin to the front. Three points are mapped. Portland stays in the index for review because its state is unknown. The companion `my-map/places.geojson` retains all four rows, with null geometry for the unresolved one. Coordinates in GeoJSON use longitude first.

The HTML works on its own with no requests on load. The map shows approximate coastlines and borders at wide scales and a coordinate grid for close-ups. It has no street tiles or routing. Add `--no-share-link` to omit the optional link to the ChibiGeo template. The renderer creates a new directory and refuses to overwrite an existing one.

## Two examples to adapt

- [Five stops from Dawarich](examples/dawarich/README.md) — select five points locally, strip device and time fields, then group them by city. [Try the GPS demo](https://chibigeo.com/agents/?demo=photos&utm_source=github&utm_medium=organic&utm_campaign=geo_agents_organic_2701&utm_content=map_readme#demo).
- [A volunteer meetup in Berlin](examples/event/README.md) — make an offline venue map, then adapt a README snippet for your own event. [Try the event demo](https://chibigeo.com/agents/?demo=event&utm_source=github&utm_medium=organic&utm_campaign=geo_agents_organic_2701&utm_content=map_readme#demo).

## Connect your agent

Find [ChibiGeo in the official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/com.chibigeo%2Fgeo-mcp/versions/latest) under `com.chibigeo/geo-mcp`. See [server discovery](registry/README.md) for directory metadata.

1. For live lookups, get a [free ChibiGeo key](https://app.chibigeo.com/users/register) and follow the [Geo MCP setup for Codex, Claude Code or Cursor](https://chibigeo.com/docs/mcp/geo-mcp/). Use your client's environment or secret settings. Keep the key out of prompts and files you share.
2. Install a skill with the [skills CLI](https://skills.sh/docs/cli). Review the files first and select the intended client and scope. Installing a skill does not configure MCP.

```sh
npx skills add ZeitFlow/geo-skills --skill map-my-list
```

3. Start a fresh session if needed. Ask your agent to use the skill by name. For example, “Use map-my-list to map Brandenburg Gate in Berlin and Montmartre in Paris. Put any uncertain places in a review list. Keep the files local.”

Substitute any of these names after `--skill`. The example paths below refer to the full repository. You can also paste their contents into your agent.

| Skill | Input | A task to try |
| --- | --- | --- |
| [map-my-list](skills/map-my-list/SKILL.md) | [Places](examples/places.json) | Make an offline HTML map and GeoJSON. Leave unresolved points out of the map. |
| [verify-places](skills/verify-places/SKILL.md) | [Venues](examples/venues.txt) | Can these two Portland venues be on the same evening walk? Check their states first. |
| [organize-photos](skills/organize-photos/SKILL.md) | [Fictional photo IDs](examples/photos.csv) | Group by city. Keep both files at the repeated point and flag the missing GPS row. |
| [geocode-csv](skills/geocode-csv/SKILL.md) | [Addresses](examples/addresses.csv) | Add coordinates to a new CSV. Keep duplicate rows and flag ambiguity and missing input. |

## What leaves your device

ChibiGeo Geo MCP provides two read-only tools. `search_places` sends a place query and `reverse_geocode` sends coordinates to the hosted service. Your agent processes the files and may use a remote model. Inspect its privacy settings before sharing private data. The offline Python renderer uses only local files. Its exports contain the approved labels and coordinates, so review them before sharing. Clicking the optional template link visits a generic campaign URL without location parameters.

Each live lookup uses one request. The [Hobby plan](https://chibigeo.com/#pricing) includes 2,500 shared requests per day and a sustained geocoding rate of one per second per key. A missing match is a valid result. Confirm ambiguous places before relying on them.

## License, data and checks

The skills, code and documentation are available under the [MIT License](LICENSE). Third-party map data retains its own terms. Keep the OpenStreetMap attribution on maps and derived data.

Example locations and geocoding results are [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The bundled overview uses [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) public domain [land](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson) and [boundary lines](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_boundary_lines_land.geojson) at 1:110m. The assets keep only geometry rounded to four decimal places.

Run the offline checks from the repository root with `python3 -B -m unittest discover -s tests`.
