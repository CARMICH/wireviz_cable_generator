# WireViz Cable Generator

Standalone Python generator for turning WireConnectionExplorer SQLite wiring data into WireViz YAML and rendered cable drawings.

The project reads `WIRE_converted.sqlite` directly. It does not require the WireConnectionExplorer Dash app to be running.

## Quick start

```powershell
python -m wireviz_cable_generator list-cables --db C:\Users\reyno\Projects\WireConnectionExplorer\WIRE_converted.sqlite
python -m wireviz_cable_generator inspect-cable --db C:\Users\reyno\Projects\WireConnectionExplorer\WIRE_converted.sqlite --cable C-128
python -m wireviz_cable_generator generate --db C:\Users\reyno\Projects\WireConnectionExplorer\WIRE_converted.sqlite --cable C-128 --connectors examples\connectors.yml --out out
```

If the `wireviz` command is installed, `generate` and `generate-all` also attempt to render SVG/HTML files. Without WireViz installed, YAML and validation reports are still written.

## Data model

Rows are grouped into cable assemblies by `wire_connections.cable_label`. Blank, `?`, and no-connect rows are skipped by default and reported as warnings.

Connector metadata is intentionally manual for the first version. Add exact device references under `connectors:` in `examples/connectors.yml`, including optional images and pin labels. Unknown connectors are still emitted from observed terminals, but the validation report flags them.

## Outputs

- `yaml/<cable>.yml` - generated WireViz source
- `svg/<cable>.svg` - rendered drawing when WireViz is installed
- `html/<cable>.html` - rendered drawing when WireViz is installed
- `reports/<cable>.validation.json` - machine-readable warnings/errors
- `reports/<cable>.validation.md` - human-readable review report
