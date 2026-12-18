import logging
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import requests
import requests_mock as requests_mock_module
from PIL import Image, ImageChops

from cryptocurrency_ePiframe._plugin import (
    API_URL,
    Plugin,
    Price,
    fetch_price,
    price_text,
    safe_area,
)
from epiframe.plugins.base import PhotoFile
from epiframe.plugins.testing import MakePhoto, MakePlugin, MakeTile, check_plugin
from epiframe.processing.orientation import SafeMargins

MARKET = {
    "symbol": "btc",
    "current_price": 43210.5,
    "price_change_percentage_24h": 1.25,
}


def test_plugin(make_plugin: MakePlugin, make_tile: MakeTile) -> None:
    plugin = make_plugin()

    check_plugin(plugin, make_tile)
    assert isinstance(plugin, Plugin)


# ------------------------------------------------------------------ the price


def test_fetch_price(requests_mock: requests_mock_module.Mocker) -> None:
    requests_mock.get(API_URL, json=[MARKET])

    assert fetch_price("Bitcoin", "USD") == Price("btc", 43210.5, 1.25)
    assert requests_mock.request_history[0].qs == {
        "ids": ["bitcoin"],
        "vs_currency": ["usd"],
    }


def test_price_without_change(requests_mock: requests_mock_module.Mocker) -> None:
    requests_mock.get(API_URL, json=[MARKET | {"price_change_percentage_24h": None}])

    assert fetch_price("bitcoin", "usd").change is None


def test_unknown_coin(requests_mock: requests_mock_module.Mocker) -> None:
    requests_mock.get(API_URL, json=[])

    with pytest.raises(ValueError, match="unknown cryptocurrency 'dogs'"):
        fetch_price("dogs", "usd")


def test_api_error(requests_mock: requests_mock_module.Mocker) -> None:
    requests_mock.get(API_URL, status_code=429)

    with pytest.raises(requests.HTTPError):
        fetch_price("bitcoin", "usd")


@pytest.mark.parametrize(
    ("price", "show_change", "text"),
    [
        (Price("btc", 43210.5, 1.25), True, "BTC:43210.50 (+1.25%)"),
        (Price("btc", 43210.5, -3.0), True, "BTC:43210.50 (-3.00%)"),
        (Price("btc", 43210.5, 0.0), True, "BTC:43210.50 (0.00%)"),
        (Price("btc", 43210.5, 1.25), False, "BTC:43210.50"),
        (Price("eth", 2.0, None), True, "ETH:2.00"),
    ],
)
def test_price_text(price: Price, show_change: bool, text: str) -> None:
    assert price_text(price, show_change) == text


# ------------------------------------------------------------------ the photo


def pixels(photo: PhotoFile) -> bytes:
    with Image.open(photo.path) as image:
        return image.convert("RGB").tobytes()


def changed_box(before: bytes, photo: PhotoFile) -> tuple[int, int, int, int]:
    """The box of the pixels the plugin changed (in the stored photo)."""
    with Image.open(photo.path) as image:
        after = image.convert("RGB")
    original = Image.frombytes("RGB", after.size, before)
    found = ImageChops.difference(after, original).getbbox()
    assert found is not None, "nothing drawn"
    return found


@pytest.fixture
def market(requests_mock: requests_mock_module.Mocker) -> Any:
    return requests_mock.get(API_URL, json=[MARKET])


@pytest.mark.usefixtures("market")
@pytest.mark.parametrize("display", ["epaper", "gray", "hdmi"])
def test_price_drawn(
    make_plugin: MakePlugin, make_photo: MakePhoto, display: str
) -> None:
    photo = make_photo(display)
    before = pixels(photo)

    make_plugin(font_color="black").postprocess_photo(photo)

    with Image.open(photo.path) as image:
        assert image.size == (photo.width, photo.height)
    left, top, _right, _bottom = changed_box(before, photo)
    assert (left, top) < (60, 60)  # the left top corner


@pytest.mark.usefixtures("market")
@pytest.mark.parametrize(
    ("position", "corner"),
    [("1", "right-top"), ("2", "left-bottom"), ("3", "right-bottom")],
)
def test_positions(
    make_plugin: MakePlugin, make_photo: MakePhoto, position: str, corner: str
) -> None:
    photo = make_photo("hdmi")
    before = pixels(photo)

    make_plugin(position=position).postprocess_photo(photo)

    left, top, right, bottom = changed_box(before, photo)
    assert (right > 900) == ("right" in corner)
    assert (bottom > 550) == ("bottom" in corner)
    assert (left < 100) == ("left" in corner)
    assert (top < 100) == ("top" in corner)


@pytest.mark.usefixtures("market")
@pytest.mark.parametrize(("rotation", "right_top"), [(90, True), (270, False)])
def test_vertical_frame(
    make_plugin: MakePlugin, make_photo: MakePhoto, rotation: int, right_top: bool
) -> None:
    """The stored photo of a vertical frame is turned: the left top corner of the
    upright photo is the right top (90) or the left bottom (270) of the file."""
    photo = make_photo("epaper", vertical=True)
    photo = PhotoFile(**{**photo.__dict__, "rotation": rotation})
    before = pixels(photo)

    make_plugin().postprocess_photo(photo)

    left, top, right, bottom = changed_box(before, photo)
    if right_top:
        assert (left > 700, top < 100) == (True, True)
    else:
        assert (right < 100, bottom > 380) == (True, True)
    assert right - left < 100 < bottom - top  # along the short side of the file


@pytest.mark.usefixtures("market")
def test_safe_margins(make_plugin: MakePlugin, make_photo: MakePhoto) -> None:
    photo = make_photo("hdmi", margins=SafeMargins(left=100, top=50))
    before = pixels(photo)

    make_plugin().postprocess_photo(photo)

    left, top, _right, _bottom = changed_box(before, photo)
    assert left >= 100
    assert top >= 50


def test_no_price_no_change(
    make_plugin: MakePlugin,
    make_photo: MakePhoto,
    requests_mock: requests_mock_module.Mocker,
    caplog: pytest.LogCaptureFixture,
) -> None:
    requests_mock.get(API_URL, exc=requests.ConnectionError("offline"))
    photo = make_photo()
    before = pixels(photo)

    with caplog.at_level(logging.WARNING):
        make_plugin().postprocess_photo(photo)

    assert pixels(photo) == before
    assert "No cryptocurrency price: offline" in caplog.text


def test_safe_area_before_epiframe_2_2(tmp_path: Path) -> None:
    photo = SimpleNamespace(path=tmp_path / "photo.bmp")  # no margins

    assert safe_area(photo, (800, 480)) == (0, 0, 800, 480)  # type: ignore[arg-type]
