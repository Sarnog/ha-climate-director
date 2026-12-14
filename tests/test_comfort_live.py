"""De gewenste temperatuur in een echte Home Assistant.

The wanted temperature inside a real Home Assistant.
"""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import timedelta

import pytest
from harness_live import LiveHome, start_house, stop_house
from live_helpers import LIVING, cold_two_rooms, two_zone_installation

from custom_components.climate_director.const import CONF_INSTALLATION
from custom_components.climate_director.engine import ModeFamily
from custom_components.climate_director.engine.comfort import stop_point
from custom_components.climate_director.number_comfort import (
    ATTR_CAPPED_TO,
    ATTR_EFFECTIVE,
    ATTR_UNTIL,
    WANTED_MAX,
    WANTED_MIN,
    ZoneWantedNumber,
    _float,
    resolve_restored,
)

pytest_plugins = ["live_fixtures"]

HEAT, COOL = ModeFamily.HEAT, ModeFamily.COOL


async def set_number(home: LiveHome, key: str, value: float) -> None:
    """Set one number the way a dashboard or an automation does."""
    await home.call("number", "set_value", {"entity_id": home.by_key(key), "value": value})
    await home.settle()


def heating_stop(home: LiveHome, zone_id: str = "woonkamer") -> float:
    zone = home.coordinator.config.zone(zone_id)
    return stop_point(zone.heat, HEAT)


class TestTheRangeOfTheWantedTemperature:
    """The range always contains the menu value, so a request can be cleared again."""

    @pytest.mark.parametrize(
        ("configured", "low", "high"),
        [(21.0, WANTED_MIN, WANTED_MAX), (-3.0, -3.0, WANTED_MAX), (38.0, WANTED_MIN, 38.0)],
    )
    def test_range_includes_configured(self, configured: float, low: float, high: float) -> None:
        entity = object.__new__(ZoneWantedNumber)
        entity._configured = configured
        assert entity.native_min_value == low
        assert entity.native_max_value == high


class TestTheEntities:
    async def test_every_duty_of_every_zone_gets_a_wanted_temperature_and_a_band(
        self, home: LiveHome
    ) -> None:
        keys = set(home.registered())
        assert {
            "zone_woonkamer_heat_wanted",
            "zone_woonkamer_heat_band",
            "zone_woonkamer_cool_wanted",
            "zone_woonkamer_cool_band",
            "zone_zolder_heat_wanted",
            "zone_zolder_heat_band",
            "heat_shift",
            "cool_shift",
            "zone_woonkamer_heat_shift",
            "zone_woonkamer_cool_shift",
            "zone_zolder_heat_shift",
            "comfort_reset_hours",
            "comfort_reset_asleep",
            "comfort_reset_away",
            "comfort_reset",
        } <= keys
        # de zolder koelt niet: dan ook geen koelentiteiten
        assert "zone_zolder_cool_wanted" not in keys
        assert "zone_zolder_cool_band" not in keys
        assert "zone_zolder_cool_shift" not in keys

    async def test_they_start_on_what_the_menu_says(self, home: LiveHome) -> None:
        assert float(home.value("zone_woonkamer_heat_wanted")) == 21.0
        assert float(home.value("zone_woonkamer_cool_wanted")) == 23.0
        assert float(home.value("zone_woonkamer_heat_band")) == 1.0
        assert float(home.value("heat_shift")) == 0.0
        assert float(home.value("comfort_reset_hours")) == 0.0
        assert home.coordinator.config is home.coordinator.base_config

    async def test_the_timer_and_the_resets_start_off(self, home: LiveHome) -> None:
        assert home.value("comfort_reset_asleep") == "off"
        assert home.value("comfort_reset_away") == "off"
        assert home.values("comfort_reset_hours")[ATTR_UNTIL] is None


class TestAskingForWarmer:
    async def test_a_warmer_wish_makes_a_cool_enough_room_start_heating(
        self, home: LiveHome
    ) -> None:
        """Met visite: 20,8 °C is gewoon warm genoeg, tot je 22 vraagt."""
        home.set("sensor.woonkamer", "20.8")
        home.set(LIVING, "off", temperature=19.0)
        await home.evaluate()
        assert home.state(LIVING) == "off"

        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await home.evaluate()
        assert home.state(LIVING) == "heat"
        assert heating_stop(home) == 22.0
        assert home.coordinator.config.zone("woonkamer").heat.start_at == 21.0

    async def test_the_house_wide_shift_moves_every_zone(self, home: LiveHome) -> None:
        await set_number(home, "heat_shift", 1.5)
        assert heating_stop(home) == 22.5
        assert heating_stop(home, "zolder") == 21.5
        assert float(home.value("heat_shift")) == 1.5
        # nul wist de verschuiving weer
        await set_number(home, "heat_shift", 0)
        assert home.coordinator.config is home.coordinator.base_config

    async def test_a_zone_shift_moves_that_zone_on_top_of_the_house(self, home: LiveHome) -> None:
        await set_number(home, "heat_shift", 0.5)
        await set_number(home, "zone_zolder_heat_shift", 1.0)
        assert heating_stop(home) == 21.5
        assert heating_stop(home, "zolder") == 21.5
        assert float(home.value("zone_zolder_heat_shift")) == 1.0
        assert home.values("zone_zolder_heat_shift")["effective_shift_celsius"] == 1.5
        # nul wist alleen de verschuiving van de zone
        await set_number(home, "zone_zolder_heat_shift", 0)
        assert heating_stop(home, "zolder") == 20.5

    async def test_asking_for_what_the_menu_says_is_no_request(self, home: LiveHome) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        assert home.coordinator.comfort.wanted
        await set_number(home, "zone_woonkamer_heat_wanted", 21.0)
        assert not home.coordinator.comfort.wanted
        assert home.coordinator.config is home.coordinator.base_config

    async def test_a_band_can_be_asked_for_and_cleared(self, home: LiveHome) -> None:
        await set_number(home, "zone_woonkamer_heat_band", 2.0)
        assert home.coordinator.config.zone("woonkamer").heat.hysteresis == 2.0
        assert float(home.value("zone_woonkamer_heat_band")) == 2.0
        await set_number(home, "zone_woonkamer_heat_band", 1.0)
        assert not home.coordinator.comfort.band


class TestHeatingAndCoolingNeverTogether:
    async def test_heating_asked_into_the_cooling_band_is_capped_and_says_so(
        self, home: LiveHome
    ) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 25.0)
        assert heating_stop(home) == 23.5
        attributes = home.values("zone_woonkamer_heat_wanted")
        assert attributes[ATTR_CAPPED_TO] == 23.5
        assert attributes[ATTR_EFFECTIVE] == 23.5
        assert float(home.value("zone_woonkamer_heat_wanted")) == 25.0

    async def test_neither_duty_runs_when_the_room_sits_between_the_two(
        self, home: LiveHome
    ) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 25.0)
        home.set("sensor.woonkamer", "23.8")
        home.set(LIVING, "off", temperature=19.0)
        await home.evaluate()
        # 23,8 °C ligt boven het afgekapte stoppunt van verwarmen en onder het aanpunt
        # van koelen (24): geen van beide taken wil iets.
        assert home.state(LIVING) == "off"

    async def test_the_cap_follows_the_cooling_wish_too(self, home: LiveHome) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await set_number(home, "zone_woonkamer_cool_wanted", 20.0)
        zone = home.coordinator.config.zone("woonkamer")
        assert zone.heat.start_at + zone.heat.hysteresis < zone.cool.start_at
        assert home.values("zone_woonkamer_cool_wanted")[ATTR_CAPPED_TO] == 21.5
        assert ATTR_CAPPED_TO not in home.values("zone_woonkamer_heat_wanted")

    async def test_an_unusable_request_falls_back_on_the_menu(self, home: LiveHome) -> None:
        zolder = home.by_key("zone_zolder_heat_band")
        await home.call("number", "set_value", {"entity_id": zolder, "value": 0.0})
        home.coordinator.comfort.band[("zolder", HEAT)] = math.nan
        home.coordinator.refresh_comfort()
        assert home.coordinator.comfort.fallen_back == ("zolder",)
        assert home.coordinator.config.zone("zolder") is home.coordinator.base_config.zone("zolder")


class TestGoingBack:
    async def test_the_button_puts_everything_back(self, home: LiveHome) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await set_number(home, "heat_shift", 1.0)
        await home.call("button", "press", {"entity_id": home.by_key("comfort_reset")})
        assert home.coordinator.config is home.coordinator.base_config
        assert float(home.value("zone_woonkamer_heat_wanted")) == 21.0
        assert float(home.value("heat_shift")) == 0.0

    async def test_nothing_lapses_by_itself_unless_asked(self, home: LiveHome, clock) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        assert home.values("comfort_reset_hours")[ATTR_UNTIL] is None
        clock.advance(days=3)
        await home.evaluate()
        assert heating_stop(home) == 22.0

    async def test_the_timer_lets_it_lapse_and_counts_from_the_last_change(
        self, home: LiveHome, clock
    ) -> None:
        await set_number(home, "comfort_reset_hours", 2)
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        assert home.values("comfort_reset_hours")[ATTR_UNTIL] is not None

        clock.advance(hours=1.5)
        await set_number(home, "zone_woonkamer_heat_wanted", 22.5)
        clock.advance(hours=1.5)
        await home.evaluate()
        assert heating_stop(home) == 22.5, "de timer liep vanaf de eerste wijziging"

        clock.advance(hours=1)
        await home.evaluate()
        assert home.coordinator.config is home.coordinator.base_config
        assert float(home.value("zone_woonkamer_heat_wanted")) == 21.0
        assert home.values("comfort_reset_hours")[ATTR_UNTIL] is None

    async def test_putting_the_house_back_on_the_menu_stops_the_timer(self, home: LiveHome) -> None:
        await set_number(home, "comfort_reset_hours", 2)
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await set_number(home, "zone_woonkamer_heat_wanted", 21.0)
        assert home.coordinator.comfort.reset_at is None

    async def test_everybody_going_to_sleep_lets_it_lapse(self, home: LiveHome) -> None:
        await home.call("switch", "turn_on", {"entity_id": home.by_key("comfort_reset_asleep")})
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        world = home.coordinator.world
        await home.evaluate()
        assert heating_stop(home) == 22.0

        home.coordinator.expire_comfort(replace(world, asleep_since=world.now))
        assert home.coordinator.config is home.coordinator.base_config

    async def test_a_house_already_asleep_when_asked_does_not_lapse_at_once(
        self, home: LiveHome
    ) -> None:
        """Alleen het inslapen telt: wie 's nachts iets instelt ziet het niet meteen vervallen."""
        await home.call("switch", "turn_on", {"entity_id": home.by_key("comfort_reset_asleep")})
        world = home.coordinator.world
        sleeping = replace(world, asleep_since=world.now)
        home.coordinator.expire_comfort(sleeping)  # eerste blik: al in slaap
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        home.coordinator.expire_comfort(sleeping)
        assert heating_stop(home) == 22.0
        home.coordinator.expire_comfort(world)  # wakker
        home.coordinator.expire_comfort(sleeping)  # opnieuw in slaap
        assert home.coordinator.config is home.coordinator.base_config

    async def test_everybody_leaving_lets_it_lapse(self, home: LiveHome) -> None:
        await home.call("switch", "turn_on", {"entity_id": home.by_key("comfort_reset_away")})
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await home.evaluate()
        assert heating_stop(home) == 22.0

        home.set("person.danny", "not_home")
        await home.evaluate()
        assert home.coordinator.config is home.coordinator.base_config

    async def test_without_the_switches_leaving_and_sleeping_change_nothing(
        self, home: LiveHome
    ) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        world = home.coordinator.world
        home.coordinator.expire_comfort(replace(world, asleep_since=world.now))
        home.set("person.danny", "not_home")
        await home.evaluate()
        assert heating_stop(home) == 22.0


class TestARestart:
    async def test_what_was_asked_survives_a_reload_and_the_timer_does_not_restart(
        self, home: LiveHome
    ) -> None:
        await set_number(home, "comfort_reset_hours", 3)
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await set_number(home, "zone_woonkamer_heat_band", 2.0)
        await set_number(home, "cool_shift", -0.5)
        await set_number(home, "zone_woonkamer_cool_shift", 1.0)
        until = home.values("comfort_reset_hours")[ATTR_UNTIL]

        assert await home.hass.config_entries.async_reload(home.entry.entry_id)
        await home.hass.async_block_till_done()

        assert heating_stop(home) == 22.0
        assert home.coordinator.config.zone("woonkamer").heat.hysteresis == 2.0
        assert home.coordinator.comfort.shift == {COOL: -0.5}
        assert home.coordinator.comfort.zone_shift == {("woonkamer", COOL): 1.0}
        assert home.coordinator.comfort.reset_hours == 3
        assert home.values("comfort_reset_hours")[ATTR_UNTIL] == until

    async def test_a_menu_change_since_beats_what_was_saved(self, home: LiveHome) -> None:
        await set_number(home, "zone_woonkamer_heat_wanted", 22.0)
        await set_number(home, "zone_woonkamer_heat_band", 2.0)

        options = dict(home.entry.options)
        data = dict(options[CONF_INSTALLATION])
        zones = [dict(item) for item in data["zones"]]
        zones[0]["heat"] = {**zones[0]["heat"], "target": 21.5, "start_at": 20.5}
        data["zones"] = zones
        options[CONF_INSTALLATION] = data
        home.hass.config_entries.async_update_entry(home.entry, options=options)
        await home.hass.async_block_till_done()
        await home.hass.async_block_till_done()

        assert float(home.value("zone_woonkamer_heat_wanted")) == 21.5
        assert heating_stop(home) == 21.5
        # de band veranderde niet in het menu (1 → 1): die vraag blijft dus staan
        assert home.coordinator.config.zone("woonkamer").heat.hysteresis == 2.0

    async def test_a_lapse_moment_in_the_past_lets_it_lapse_at_the_first_decision(self) -> None:
        live = await start_house(two_zone_installation(), states=cold_two_rooms())
        try:
            await set_number(live, "comfort_reset_hours", 1)
            await set_number(live, "zone_woonkamer_heat_wanted", 22.0)
            live.coordinator.comfort.reset_at = live.coordinator.comfort.reset_at - timedelta(
                hours=5
            )
            await live.evaluate()
            assert live.coordinator.config is live.coordinator.base_config
        finally:
            await stop_house(live)


class TestRestoring:
    @pytest.mark.parametrize(
        ("configured", "last_value", "last_configured", "expected"),
        [
            (21.0, None, 21.0, None),
            (21.0, 22.0, None, None),
            (21.0, 22.0, 20.0, None),
            (21.0, 21.0, 21.0, None),
            (21.0, 22.5, 21.0, 22.5),
        ],
    )
    def test_the_menu_wins_when_it_changed_and_an_equal_value_is_no_request(
        self,
        configured: float,
        last_value: float | None,
        last_configured: float | None,
        expected: float | None,
    ) -> None:
        assert resolve_restored(configured, last_value, last_configured) == expected


class TestReadingNumbers:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("21.5", 21.5),
            (3, 3.0),
            ("unavailable", None),
            (None, None),
            ("nan", None),
            ("inf", None),
        ],
    )
    def test_only_a_finite_number_counts(self, raw: object, expected: float | None) -> None:
        assert _float(raw) == expected
