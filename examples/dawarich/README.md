# Five Dawarich points to a city index

[Try the GPS demo](https://chibigeo.com/agents/?demo=photos&utm_source=github&utm_medium=organic&utm_campaign=geo_agents_organic_2701&utm_content=map_readme#demo) or use the files here. [points.json](points.json) follows the [Dawarich point export format](https://github.com/Freika/dawarich/blob/master/app/serializers/exports/point_geojson_serializer.rb). The five locations are public landmarks. The times and device ID are invented.

## Extract locally

Run from the repository root with Python 3.9 or later.

```sh
python3 examples/dawarich/select_stops.py examples/dawarich/points.json --pick 1 2 3 4 5 --out five-stops.csv
```

Open `five-stops.csv`. The first line after the header should be `stop_1,48.8867054,2.3415715`. GeoJSON stores longitude first. The script reverses the order for the CSV, assigns fresh labels and drops every property. It makes no network requests and refuses to overwrite an existing file.

## Group by city

Compare with [cities.csv](cities.csv) offline. To repeat the lookup with a [configured agent](../../README.md#connect-your-agent), try this prompt on the public sample.

> Use organize-photos on five-stops.csv. These five sample coordinates are public. Send only latitude and longitude to ChibiGeo reverse_geocode, in English, once per distinct pair and at least one second apart. Write a new city index with file_id, country, region, city and status. Leave missing fields empty, flag unresolved points and omit exact positions and street addresses. Keep the input unchanged.

The sample returned Paris, Berlin, Kraków, Warsaw and Portland in Oregon on 30 December 2026. Berlin had no separate region. Five distinct points used five lookups. Labels can change as the map is updated. Data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

## Use your own export

1. In Dawarich, open **Points**, choose a short date range and export GeoJSON. Download the ZIP from **Exports** and extract the JSON locally. The script loads the file into memory.
2. In a local editor, review the `features` array. Choose five public points yourself. Each number after `--pick` is a position starting at 1. The chosen order becomes the order of the CSV. This step does not infer visits or dwell time.
3. Replace the sample path, the five numbers and the output path. Keep both files outside shared folders, source control and agent workspaces. Review the CSV before giving it to any agent. It still contains exact locations.
4. Only use hosted lookup for coordinates you agree to disclose to your agent provider and ChibiGeo. Never upload the full export. Skip the lookup to keep all positions local. Remove the intermediate CSV when finished.
