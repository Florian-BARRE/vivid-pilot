# ====== Code Summary ======
# Tests of the house package view: a signed-in user, administrator or not,
# reads a package of the folder; nobody reads one without signing in, and no
# name reaches a file outside the folder or over the size bound.

from __future__ import annotations

from pathlib import Path

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.vivid_pilot.const import HOUSE_PACKAGE_FOLDER, HOUSE_PACKAGE_URL
from custom_components.vivid_pilot.house import HousePackageSettings, HousePackageView

URL = "/api/test_house"
PACKAGE = b"PK\x03\x04 a made-up package"
MAX_BYTES = 64


@pytest.fixture
async def folder(hass: HomeAssistant, tmp_path: Path) -> Path:
    """A folder of packages served by a view of its own, beside a file it must not serve."""
    await async_setup_component(hass, "http", {})
    houses = tmp_path / "houses"
    houses.mkdir()
    (houses / "demo.zip").write_bytes(PACKAGE)
    (tmp_path / "secret.zip").write_bytes(b"outside the folder")
    settings = HousePackageSettings(
        url=URL, view_name="api:test_house", folder=houses, max_bytes=MAX_BYTES
    )
    hass.http.register_view(HousePackageView(hass, settings))
    return houses


async def test_a_signed_in_user_reads_a_package(folder: Path, hass_client) -> None:
    client = await hass_client()
    answer = await client.get(f"{URL}/demo.zip")
    assert answer.status == 200
    assert await answer.read() == PACKAGE
    assert answer.headers["Content-Type"] == "application/zip"
    assert answer.headers["Cache-Control"] == "private, no-cache"
    assert answer.headers["X-Content-Type-Options"] == "nosniff"


async def test_a_user_who_is_not_an_administrator_reads_it_too(
    folder: Path, hass_client, hass_read_only_access_token: str
) -> None:
    """A dashboard is shown to every user of the home."""
    client = await hass_client(hass_read_only_access_token)
    answer = await client.get(f"{URL}/demo.zip")
    assert answer.status == 200
    assert await answer.read() == PACKAGE


async def test_nobody_reads_a_package_without_signing_in(folder: Path, hass_client_no_auth) -> None:
    client = await hass_client_no_auth()
    answer = await client.get(f"{URL}/demo.zip")
    assert answer.status == 401
    assert PACKAGE not in await answer.read()


async def test_a_wrong_token_is_refused(folder: Path, hass_client) -> None:
    client = await hass_client("not-a-token")
    assert (await client.get(f"{URL}/demo.zip")).status == 401


@pytest.mark.parametrize(
    "name",
    [
        "missing.zip",
        "..%2Fsecret.zip",
        "%2E%2E%2Fsecret.zip",
        "..%5Csecret.zip",
        "sub%2Fdemo.zip",
        "demo.zip%00.png",
        "Demo.zip",
        "demo.glb",
        "demo",
        ".zip",
        "a" * 65 + ".zip",
    ],
)
async def test_a_name_that_is_not_a_package_of_the_folder_is_not_found(
    folder: Path, hass_client, name: str
) -> None:
    client = await hass_client()
    answer = await client.get(f"{URL}/{name}")
    assert answer.status in (400, 404)
    assert b"outside the folder" not in await answer.read()


async def test_a_link_out_of_the_folder_is_not_followed(folder: Path, hass_client) -> None:
    (folder / "link.zip").symlink_to(folder.parent / "secret.zip")
    client = await hass_client()
    answer = await client.get(f"{URL}/link.zip")
    assert answer.status == 404
    assert b"outside the folder" not in await answer.read()


async def test_a_folder_named_like_a_package_is_not_found(folder: Path, hass_client) -> None:
    (folder / "folder.zip").mkdir()
    client = await hass_client()
    assert (await client.get(f"{URL}/folder.zip")).status == 404


async def test_a_package_over_the_bound_is_refused(folder: Path, hass_client) -> None:
    (folder / "big.zip").write_bytes(b"x" * (MAX_BYTES + 1))
    (folder / "full.zip").write_bytes(b"x" * MAX_BYTES)
    client = await hass_client()
    assert (await client.get(f"{URL}/big.zip")).status == 413
    assert (await client.get(f"{URL}/full.zip")).status == 200


async def test_a_missing_folder_is_not_an_error(
    hass: HomeAssistant, tmp_path: Path, hass_client
) -> None:
    """Nobody has dropped a package yet: the folder does not exist."""
    await async_setup_component(hass, "http", {})
    settings = HousePackageSettings(
        url=URL, view_name="api:test_house", folder=tmp_path / "absent", max_bytes=MAX_BYTES
    )
    hass.http.register_view(HousePackageView(hass, settings))
    client = await hass_client()
    assert (await client.get(f"{URL}/demo.zip")).status == 404


async def test_the_integration_serves_the_folder_of_the_configuration(
    hass: HomeAssistant, loaded, hass_client, hass_client_no_auth
) -> None:
    """The real route: closed without signing in, and bound to its own folder."""
    view = loaded.runtime_data.house
    assert view.url == f"{HOUSE_PACKAGE_URL}/{{name}}"
    assert view.requires_auth
    assert view._settings.folder == Path(hass.config.path(HOUSE_PACKAGE_FOLDER))
    assert (await (await hass_client_no_auth()).get(f"{HOUSE_PACKAGE_URL}/demo.zip")).status == 401
    assert (await (await hass_client()).get(f"{HOUSE_PACKAGE_URL}/demo.zip")).status == 404


async def test_a_reload_does_not_add_the_route_twice(hass: HomeAssistant, loaded) -> None:
    """aiohttp refuses a route added twice; a reload of the entry must pass."""
    assert await hass.config_entries.async_reload(loaded.entry_id)
    await hass.async_block_till_done()
    assert loaded.state.value == "loaded"
