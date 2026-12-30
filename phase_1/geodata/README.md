# Geographic data of phase 1

Both files use the Swiss grid CH1903+ / LV95 (EPSG:2056), in metres, like the road network of the model.

| Path | Content | Source |
|---|---|---|
| `model_region/Zurich_region_plus_5km.shp`, with its `.shx`, `.dbf`, `.prj` and `.cpg` | The region for which the digital twin is enabled: one polygon of 905.5 km². Its name in the file is "Highlighted region union 5 km buffer of City of Zurich" | Given by Lorenzo on 30 Dec 2026 |
| `city_districts/Stadtkreise.geojson` | The 12 districts of the city of Zurich (*Stadtkreise*): 12 polygons, 91.9 km² together. The property `bezeichnung` holds the name, from `Kreis 1` to `Kreis 12` | Open data of the city of Zurich, dataset [*Stadtkreise*](https://data.stadt-zuerich.ch/dataset/geo_stadtkreise), layer `adm_stadtkreise_a`, licence CC0. Downloaded on 30 Dec 2026 (645,097 bytes) |

## Use

- **Zones of the service area.** The service area is a set of zones, and the zones are the 12 districts (Lorenzo, 30 Dec 2026).
  An experiment file names the file and the property of the names:

  ```yaml
  zones:
    file: ../../geodata/city_districts/Stadtkreise.geojson   # relative to the experiment file
    name_property: bezeichnung
  ```

  The choices of the knob `service_area` are then names of districts. The program copies the file into the results
  folder of the experiment, so that the report can draw maps.
- **Region of the model.** Each zone must lie inside the region. All the corner points of the 12 districts do (checked on
  30 Dec 2026).

## Download the districts again

Run this in Git Bash, on Linux or on macOS, in the folder `phase_1/geodata/city_districts`. The check: the last command
prints 12.

```bash
curl -o Stadtkreise.geojson "https://www.ogd.stadt-zuerich.ch/wfs/geoportal/Stadtkreise?SERVICE=WFS&VERSION=1.1.0&REQUEST=GetFeature&TYPENAME=adm_stadtkreise_a&OUTPUTFORMAT=application/vnd.geo%2Bjson&SRSNAME=EPSG:2056"
grep -o '"bezeichnung"' Stadtkreise.geojson | wc -l
```
