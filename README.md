# Cryptocurrency_ePiframe

<img align="right" src="https://github.com/MikeGawi/cryptocurrency_ePiframe/blob/master/assets/curr.gif" width="400">

<img src="https://raw.githubusercontent.com/MikeGawi/cryptocurrency_ePiframe/badges/tests.svg" alt="tests"> <img src="https://raw.githubusercontent.com/MikeGawi/cryptocurrency_ePiframe/badges/coverage.svg" alt="coverage"> <img src="https://raw.githubusercontent.com/MikeGawi/cryptocurrency_ePiframe/badges/ruff.svg" alt="ruff"> <img src="https://raw.githubusercontent.com/MikeGawi/cryptocurrency_ePiframe/badges/mypy.svg" alt="mypy"> <img src="https://raw.githubusercontent.com/MikeGawi/cryptocurrency_ePiframe/badges/epiframe.svg" alt="ePiframe">

Plugin that displays cryptocurrency price and percentage change on [ePiframe](https://github.com/MikeGawi/ePiframe)

This plugin has been created with [ePiframe_plugin](https://github.com/MikeGawi/ePiframe_plugin) template.

It uses free [CoinGecko Crypto API](https://www.coingecko.com/en/api).

<br clear="right">

## Requirements

* [ePiframe](https://github.com/MikeGawi/ePiframe) 2.0 or newer (Plugin API v2). For ePiframe 1.x use the version
  of this plugin from before ePiframe 2.0.

## How it works

* The price comes from the free CoinGecko API on every photo change (mind its rate limits with short intervals).
* Without network or price data the photo is shown without the price (a warning is logged).
* The text uses the font of ePiframe's weather stamp; position, size and color are configurable.
* With ePiframe 2.2 or newer the text stays inside the display safe margins (*Settings → Display → Calibrate display margins*), away from the edges a frame's mount hides.

## Installation

On ePiframe 2.4 or newer: *Plugins - Install* in the WebUI, then restart the service (*Tools - Restart Service*).

By hand, on working ePiframe:

* Clone to ePiframe plugins path:
	```
	cd <ePiframe path>/plugins
	git clone https://github.com/MikeGawi/cryptocurrency_ePiframe cryptocurrency_ePiframe
	```

OR

* Download and extract:
	```
	cd <ePiframe path>/plugins
	wget -q https://github.com/MikeGawi/cryptocurrency_ePiframe/archive/master.zip -O cryptocurrency_ePiframe.zip
	unzip cryptocurrency_ePiframe.zip
	mv cryptocurrency_ePiframe-master cryptocurrency_ePiframe
	rm cryptocurrency_ePiframe.zip
	```

With the ePiframe DEB package the plugins folder is */var/lib/epiframe/plugins* (owned by the `epiframe` user:
`cd /var/lib/epiframe/plugins` and `sudo -u epiframe git clone ...`).

## Configuration

* Configure with the file [*config.cfg*](https://github.com/MikeGawi/cryptocurrency_ePiframe/blob/master/config.cfg) inside *ePiframe_path/plugins/cryptocurrency_ePiframe*

OR

* In ePiframe WebUI (if enabled) under *Plugins - Cryptocurrency*

Check the configuration with `epiframe check-config` and restart the ePiframe service (*Tools - Restart Service*
in the WebUI or `sudo systemctl restart ePiframe`) to see the plugin in the WebUI.

The plugin folder name must stay a valid Python name (letters, digits, `_`), e.g. `cryptocurrency_ePiframe`: ePiframe
skips plugins in folders with dashes or dots.

## Development

The tests run in the ePiframe environment (a checkout of ePiframe 2.4 or newer, set up with `uv sync`; the test
fixtures are in `epiframe.plugins.testing`):

```
cd <ePiframe checkout>/plugins
git clone https://github.com/MikeGawi/cryptocurrency_ePiframe cryptocurrency_ePiframe
cd cryptocurrency_ePiframe
uv run --project ../.. ruff check . && uv run --project ../.. ruff format --check .
uv run --project ../.. pytest --cov
(cd .. && uv run --project .. mypy --config-file cryptocurrency_ePiframe/pyproject.toml -p cryptocurrency_ePiframe)
```

The [workflow](.github/workflows/plugin.yml) runs the same on every push and pull request (the shared workflow of
[ePiframe_plugin](https://github.com/MikeGawi/ePiframe_plugin/blob/master/docs/SETUP.md#ci-and-badges)) and keeps
the badges up to date.
