# A Berlin volunteer map for a project README

Imagine volunteers documenting public landmarks around Museum Island. They need a map for five teams, and nobody needs an attendee list. This fictional program uses Berlin Cathedral, Altes Museum, Bode Museum, Neues Museum and Humboldt Forum. The pins identify landmarks. Confirm meeting points, entrances and access separately.

[Try the interactive example](https://chibigeo.com/agents/?demo=event&utm_source=github&utm_medium=organic&utm_campaign=geo_agents_organic_2701&utm_content=map_readme#demo) or render the [five venues](berlin.json) from the repository root with Python 3.9 or later. No account or network is required.

```sh
python3 skills/map-my-list/scripts/render.py examples/event/berlin.json --out my-map
```

Open `my-map/index.html` offline and select each of the five names. Each numbered pin should highlight. A recipient can open just this HTML file. The companion `my-map/places.geojson` contains five features for use in other tools.

## Adapt it for your event

Replace the labels and coordinates in a copy of `berlin.json` with public venues from your program. Keep volunteer names, home addresses, attendance times and internal notes out of the files. If you only have names, give the following prompt and your public list to an agent with [map-my-list and Geo MCP](../../README.md#connect-your-agent).

> Make an offline HTML map and GeoJSON of these public venues in [city, country], in program order. Use map-my-list. Check each venue against the city and feature type. Ask me to resolve ambiguous results. Leave uncertain locations in the index without coordinates. Save the files locally for review.

For Altes Museum, the search found both a museum and a nearby information board. Check feature types even when the name matches. The sample uses the museum.

Copy the reviewed files into a `map/` folder next to your README and adapt the following text. Keep the data attribution.

```md
### Volunteer meeting places

[Download the offline venue map](map/index.html) · [GeoJSON](map/places.geojson)

Save the HTML file and open it in a browser. Select your team's venue to find its pin.
Check the event program for the exact entrance and time.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
[Make a map for your own event](https://chibigeo.com/agents/?demo=event#demo).
```

The optional “Make your own map” link in the HTML opens the ChibiGeo template with campaign tags. It sends no labels or coordinates. To remove the link, render into a fresh directory with `--no-share-link`. The files themselves always contain the selected locations.
