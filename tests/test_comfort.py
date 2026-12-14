"""Tests voor de gewenste temperatuur: afleiden, afkappen en terugvallen.

Tests for the wanted temperature: deriving, capping and falling back.
"""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from custom_components.climate_director.engine import (
    DirectorConfig,
    ModeFamily,
    ModeSettings,
    Source,
    Zone,
    validate,
)
from custom_components.climate_director.engine.comfort import (
    GAP,
    SHIFT_LIMIT,
    Comfort,
    apply_comfort,
    stop_point,
)

HEAT, COOL = ModeFamily.HEAT, ModeFamily.COOL


HEAT_21 = ModeSettings(target=21.0, start_at=20.0, hysteresis=1.0)
COOL_23 = ModeSettings(target=23.0, start_at=24.0, hysteresis=1.0)


def zone_with(
    heat: ModeSettings | None = HEAT_21,
    cool: ModeSettings | None = COOL_23,
    zone_id: str = "z",
) -> Zone:
    """Return the zone of the user's screenshot: heat 21/20/1, cool 23/24/1."""
    return Zone(
        zone_id=zone_id,
        name=zone_id,
        indoor_sensor="sensor.t",
        sources=(Source("s", "climate.x"),),
        heat=heat,
        cool=cool,
    )


def config_of(*zones: Zone) -> DirectorConfig:
    return DirectorConfig(zones=zones)


def only(applied, zone_id: str = "z") -> Zone:
    zone = applied.config.zone(zone_id)
    assert zone is not None
    return zone


class TestWithoutRequests:
    def test_the_same_object_comes_back(self) -> None:
        """Zonder verzoeken verandert er niets, ook niet het object."""
        config = config_of(zone_with())
        applied = apply_comfort(config, Comfort())
        assert applied.config is config
        assert applied.capped == () and applied.fallen_back == ()

    def test_a_shift_of_zero_is_no_request(self) -> None:
        config = config_of(zone_with())
        assert apply_comfort(config, Comfort(shift={HEAT: 0.0})).config is config

    def test_asking_for_what_the_menu_says_changes_nothing(self) -> None:
        """Hetzelfde gevraagd als geconfigureerd: de zone blijft hetzelfde object."""
        config = config_of(zone_with())
        applied = apply_comfort(config, Comfort(wanted={("z", HEAT): 21.0}))
        assert applied.config.zones[0] is config.zones[0]


class TestDeriving:
    def test_the_stop_point_is_the_wanted_temperature(self) -> None:
        assert stop_point(ModeSettings(target=21.0, start_at=20.0, hysteresis=1.0), HEAT) == 21.0
        assert stop_point(ModeSettings(target=23.0, start_at=24.0, hysteresis=1.0), COOL) == 23.0

    def test_warmer_heating_moves_all_three_numbers_together(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(wanted={("z", HEAT): 22.0}))
        heat = only(applied).heat
        assert (heat.target, heat.start_at, heat.hysteresis) == (22.0, 21.0, 1.0)
        assert stop_point(heat, HEAT) == 22.0
        assert only(applied).cool == zone_with().cool

    def test_cooler_cooling_moves_all_three_numbers_together(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(wanted={("z", COOL): 25.0}))
        cool = only(applied).cool
        assert (cool.target, cool.start_at, cool.hysteresis) == (25.0, 26.0, 1.0)

    def test_a_band_moves_the_switch_on_point_only(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(band={("z", HEAT): 2.0}))
        heat = only(applied).heat
        assert (heat.target, heat.start_at, heat.hysteresis) == (21.0, 19.0, 2.0)

    def test_the_setpoint_keeps_its_configured_distance_to_the_stop_point(self) -> None:
        """Een ketel die bewust 1 °C boven het stoppunt mikt, blijft dat doen."""
        zone = zone_with(heat=ModeSettings(target=22.0, start_at=20.0, hysteresis=1.0))
        applied = apply_comfort(config_of(zone), Comfort(wanted={("z", HEAT): 19.0}))
        heat = only(applied).heat
        assert heat.target == 20.0 and heat.start_at == 18.0

    def test_the_setpoint_never_lands_on_the_wrong_side_of_the_switch_on_point(self) -> None:
        """Een setpoint onder het stoppunt blijft een setpoint boven het aanpunt."""
        zone = zone_with(heat=ModeSettings(target=20.0, start_at=20.0, hysteresis=2.0))
        applied = apply_comfort(config_of(zone), Comfort(wanted={("z", HEAT): 23.0}))
        heat = only(applied).heat
        assert heat.target >= heat.start_at
        zone = zone_with(cool=ModeSettings(target=24.0, start_at=24.0, hysteresis=2.0))
        applied = apply_comfort(config_of(zone), Comfort(wanted={("z", COOL): 25.0}))
        cool = only(applied).cool
        assert cool.target <= cool.start_at

    def test_the_house_wide_shift_comes_on_top_of_every_zone(self) -> None:
        config = config_of(zone_with(zone_id="a"), zone_with(zone_id="b"))
        applied = apply_comfort(config, Comfort(wanted={("a", HEAT): 20.5}, shift={HEAT: 1.5}))
        assert stop_point(only(applied, "a").heat, HEAT) == 22.0
        assert stop_point(only(applied, "b").heat, HEAT) == 22.5
        assert only(applied, "b").cool == zone_with().cool

    def test_a_zone_shift_comes_on_top_of_the_house_wide_one(self) -> None:
        config = config_of(zone_with(zone_id="a"), zone_with(zone_id="b"))
        applied = apply_comfort(config, Comfort(shift={HEAT: 1.0}, zone_shift={("a", HEAT): 0.5}))
        assert stop_point(only(applied, "a").heat, HEAT) == 22.5
        assert stop_point(only(applied, "b").heat, HEAT) == 22.0

    def test_a_zone_shift_alone_moves_only_that_zone(self) -> None:
        config = config_of(zone_with(zone_id="a"), zone_with(zone_id="b"))
        applied = apply_comfort(config, Comfort(zone_shift={("a", HEAT): -1.0}))
        assert stop_point(only(applied, "a").heat, HEAT) == 20.0
        assert only(applied, "b").heat == zone_with().heat

    def test_house_and_zone_shift_together_stay_within_the_limit(self) -> None:
        comfort = Comfort(shift={HEAT: 5.0}, zone_shift={("a", HEAT): 5.0, ("b", HEAT): -5.0})
        assert comfort.shift_for("a", HEAT) == SHIFT_LIMIT
        assert comfort.shift_for("b", HEAT) == 0.0
        assert (
            Comfort(shift={COOL: -5.0}, zone_shift={("a", COOL): -5.0}).shift_for("a", COOL)
            == -SHIFT_LIMIT
        )

    def test_a_zone_shift_of_zero_is_no_request(self) -> None:
        config = config_of(zone_with())
        assert apply_comfort(config, Comfort(zone_shift={("z", HEAT): 0.0})).config is config

    def test_a_zone_shift_is_capped_against_cooling_too(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(zone_shift={("z", HEAT): 4.0}))
        assert [c.family for c in applied.capped] == [HEAT]
        assert stop_point(only(applied).heat, HEAT) < only(applied).cool.start_at

    def test_a_zone_without_the_duty_is_left_alone(self) -> None:
        zone = zone_with(cool=None)
        applied = apply_comfort(config_of(zone), Comfort(shift={COOL: 2.0, HEAT: 1.0}))
        assert only(applied).cool is None
        assert stop_point(only(applied).heat, HEAT) == 22.0

    def test_a_zone_with_cooling_only_follows_its_request(self) -> None:
        zone = zone_with(heat=None)
        applied = apply_comfort(config_of(zone), Comfort(wanted={("z", COOL): 22.0}))
        assert only(applied).heat is None
        assert stop_point(only(applied).cool, COOL) == 22.0

    def test_the_derived_configuration_validates_like_the_original(self) -> None:
        config = config_of(zone_with())
        applied = apply_comfort(config, Comfort(wanted={("z", HEAT): 22.5, ("z", COOL): 25.0}))
        assert set(validate(applied.config)) <= set(validate(config)) | set()


class TestHeatingAndCoolingStayApart:
    """Verwarmen en koelen mogen nooit tegelijk: de afgeleide set blijft eerlijk."""

    def test_heating_pushed_into_the_cooling_band_is_capped(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(wanted={("z", HEAT): 25.0}))
        heat = only(applied).heat
        stop = stop_point(heat, HEAT)
        assert stop == 24.0 - GAP == 23.5
        assert stop < only(applied).cool.start_at
        assert [(c.family, c.asked, c.got) for c in applied.capped] == [(HEAT, 25.0, 23.5)]
        assert applied.fallen_back == ()

    def test_the_cap_follows_a_wider_heating_band_too(self) -> None:
        """Een brede band dient niet in het koelen te steken via het aanpunt."""
        config = config_of(zone_with())
        applied = apply_comfort(
            config, Comfort(wanted={("z", HEAT): 30.0}, band={("z", HEAT): 4.0})
        )
        heat, cool = only(applied).heat, only(applied).cool
        assert heat.start_at < cool.start_at - cool.hysteresis
        assert heat.start_at + heat.hysteresis < cool.start_at

    def test_cooling_pushed_into_the_heating_band_is_capped(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(wanted={("z", COOL): 19.0}))
        cool = only(applied).cool
        assert only(applied).heat.start_at + only(applied).heat.hysteresis < cool.start_at
        assert only(applied).heat.start_at < stop_point(cool, COOL)
        assert [c.family for c in applied.capped] == [COOL]
        assert applied.capped[0].asked == 19.0

    def test_the_one_that_moved_furthest_towards_the_other_is_capped(self) -> None:
        applied = apply_comfort(
            config_of(zone_with()),
            Comfort(wanted={("z", HEAT): 22.5, ("z", COOL): 20.0}),
        )
        assert [c.family for c in applied.capped] == [COOL]
        # verwarmen bewoog 1,5, koelen 3: verwarmen mag zijn zin houden
        assert stop_point(only(applied).heat, HEAT) == 22.5

    def test_a_tie_goes_to_heating(self) -> None:
        applied = apply_comfort(
            config_of(zone_with()),
            Comfort(wanted={("z", HEAT): 23.5, ("z", COOL): 21.5}),
        )
        assert [c.family for c in applied.capped] == [HEAT]

    def test_a_house_wide_shift_is_capped_per_zone(self) -> None:
        config = config_of(zone_with(zone_id="a"), zone_with(zone_id="b"))
        applied = apply_comfort(config, Comfort(shift={HEAT: 4.0}))
        assert {c.zone_id for c in applied.capped} == {"a", "b"}
        for zone in applied.config.zones:
            assert stop_point(zone.heat, HEAT) < zone.cool.start_at

    def test_moving_away_from_the_other_duty_is_never_capped(self) -> None:
        applied = apply_comfort(
            config_of(zone_with()), Comfort(wanted={("z", HEAT): 18.0, ("z", COOL): 27.0})
        )
        assert applied.capped == ()

    def test_a_zone_already_configured_too_close_is_not_blamed_on_the_request(self) -> None:
        """Wat al zo stond wordt niet 'afgekapt'; de zone valt gewoon terug."""
        close = zone_with(
            heat=ModeSettings(target=22.0, start_at=21.0, hysteresis=1.0),
            cool=ModeSettings(target=22.3, start_at=22.3, hysteresis=0.1),
        )
        applied = apply_comfort(config_of(close), Comfort(wanted={("z", HEAT): 21.0}))
        assert applied.capped == ()


class TestWhenTheRequestIsNotUsable:
    @pytest.mark.parametrize("bad", [math.nan, math.inf, -50.0, 99.0])
    def test_an_unreadable_or_absurd_value_falls_back_on_the_menu(self, bad: float) -> None:
        config = config_of(zone_with(cool=None, zone_id="a"), zone_with(cool=None, zone_id="b"))
        applied = apply_comfort(config, Comfort(wanted={("a", HEAT): bad, ("b", HEAT): 22.0}))
        assert only(applied, "a") is config.zones[0]
        assert stop_point(only(applied, "b").heat, HEAT) == 22.0
        assert applied.fallen_back == ("a",)

    def test_a_negative_band_falls_back(self) -> None:
        config = config_of(zone_with())
        applied = apply_comfort(config, Comfort(band={("z", HEAT): -1.0}))
        assert applied.fallen_back == ("z",)
        assert applied.config.zones[0] is config.zones[0]

    def test_a_value_beyond_the_range_next_to_cooling_is_capped_not_trusted(self) -> None:
        applied = apply_comfort(config_of(zone_with()), Comfort(wanted={("z", HEAT): 99.0}))
        assert applied.capped[0].asked == 99.0
        assert stop_point(only(applied).heat, HEAT) == 23.5

    def test_a_cap_that_still_leaves_the_zone_unsound_falls_back(self) -> None:
        """Verwarmen kan nergens heen als het koelen al op de bodem van het bereik staat."""
        zone = zone_with(
            heat=ModeSettings(target=-17.0, start_at=-17.5, hysteresis=0.5),
            cool=ModeSettings(target=-16.0, start_at=-15.0, hysteresis=1.0),
        )
        applied = apply_comfort(
            config_of(zone), Comfort(wanted={("z", HEAT): -10.0}, band={("z", HEAT): 10.0})
        )
        assert applied.fallen_back == ("z",)
        assert applied.config.zones[0] is zone

    def test_the_result_is_always_a_frozen_replacement(self) -> None:
        config = config_of(zone_with())
        applied = apply_comfort(config, Comfort(shift={HEAT: 1.0}))
        assert config.zones[0].heat == zone_with().heat
        assert replace(applied.config) == applied.config
