"""De gewenste temperatuur als één knop: afleiden, afkappen, terugvallen.

The wanted temperature as one dial: derive, cap, fall back.

De configuratie kent per taak drie samenhangende getallen: het setpoint, het
aanpunt en de dode band. Wie het warmer wil, moet ze alle drie aanpassen, en op
elkaar laten aansluiten. Dit bestand maakt er één vraag van: *tot welke
temperatuur* moet de zone verwarmen (of koelen), en *hoe ver* mag hij zakken
(of oplopen) voor hij weer begint. De rest volgt daaruit.

* Verwarmen stopt bij `gewenst` en begint bij `gewenst - band`.
* Koelen stopt bij `gewenst` en begint bij `gewenst + band`.
* Het setpoint houdt zijn afstand tot het stoppunt zoals de configuratie hem
  had; bij een standaardconfiguratie is dat nul.

Een huisbrede verschuiving telt bij het gewenste punt van elke zone op. Een
verschuiving per zone telt daar nog bij op; samen blijven ze binnen `SHIFT_LIMIT`
(±5 °C), dus het hele huis +5 en een zone nog eens +5 geeft voor die zone +5.

Het resultaat is een nieuwe, onveranderlijke `DirectorConfig`; `decide()` en de
rest van de engine merken er niets van. Zonder invoer komt precies dezelfde
configuratie terug, hetzelfde object, zodat er standaard niets verandert.

The configuration holds three related numbers per duty: the setpoint, the
switch-on point and the dead band. Wanting it warmer means changing all three
and keeping them in step. This file turns that into one question: *up to which
temperature* should the zone heat (or cool), and *how far* may it drift before
it starts again. The rest follows.

* Heating stops at `wanted` and starts at `wanted - band`.
* Cooling stops at `wanted` and starts at `wanted + band`.
* The setpoint keeps its distance to the stop point as the configuration had
  it; in a default configuration that is zero.

A house-wide shift is added to every zone's wanted point. A per-zone shift is
added on top of that; together they stay within `SHIFT_LIMIT` (±5 °C), so the
whole house +5 and one zone another +5 still gives +5 for that zone.

The result is a new, immutable `DirectorConfig`; `decide()` and the rest of
the engine notice nothing. Without input the very same configuration comes
back, the same object, so by default nothing changes.

**Heating and cooling never together.** The two duties of a zone must stay
apart by at least `GAP`. When the wanted values would breach that, the one
that moved furthest towards the other is capped (ties go to heating) and the
cap is reported. Whatever stays unsound after that makes the whole zone fall
back on its configured values.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field, replace

from .families import ModeFamily
from .models import DirectorConfig, ModeSettings, Zone

#: Minimale afstand tussen het stoppunt van de ene taak en het aanpunt van de
#: andere, in graden. Kleiner dan de stap van het formulier.
#:
#: Minimum distance between one duty's stop point and the other's start point,
#: in degrees. Smaller than the form's step.
GAP = 0.5

#: Het redelijke bereik, gelijk aan dat van het formulier (-20 tot 40 °C).
#: The sensible range, equal to the form's (-20 to 40 °C).
LOWEST = -20.0
HIGHEST = 40.0

#: De grootste verschuiving, naar boven of beneden, huisbreed en per zone samen.
#: The largest shift, up or down, house-wide and per zone together.
SHIFT_LIMIT = 5.0

_Key = tuple[str, ModeFamily]


@dataclass(frozen=True, slots=True)
class Comfort:
    """What somebody asked for at run time, on top of the configuration."""

    wanted: Mapping[_Key, float] = field(default_factory=dict)
    """Gewenste temperatuur per `(zone_id, taak)`; ontbreekt hij, dan geldt de configuratie."""

    band: Mapping[_Key, float] = field(default_factory=dict)
    """Dode band per `(zone_id, taak)`; ontbreekt hij, dan geldt de configuratie."""

    shift: Mapping[ModeFamily, float] = field(default_factory=dict)
    """Huisbrede verschuiving per taak, opgeteld bij elke zone."""

    zone_shift: Mapping[_Key, float] = field(default_factory=dict)
    """Verschuiving per `(zone_id, taak)`, bovenop de huisbrede; samen hooguit `SHIFT_LIMIT`."""

    def is_empty(self) -> bool:
        """Return whether nothing was asked, so the configuration stays as it is."""
        return not (
            self.wanted
            or self.band
            or any(value != 0 for value in self.shift.values())
            or any(value != 0 for value in self.zone_shift.values())
        )

    def shift_for(self, zone_id: str, family: ModeFamily) -> float:
        """Return the shift in force for one zone and duty: house and zone, capped together."""
        total = self.shift.get(family, 0.0) + self.zone_shift.get((zone_id, family), 0.0)
        return min(max(total, -SHIFT_LIMIT), SHIFT_LIMIT)


@dataclass(frozen=True, slots=True)
class Capped:
    """One wanted temperature that had to be pulled back."""

    zone_id: str
    family: ModeFamily
    asked: float
    got: float


@dataclass(frozen=True, slots=True)
class Applied:
    """The configuration to decide with, and what was changed on the way."""

    config: DirectorConfig
    capped: tuple[Capped, ...] = ()
    fallen_back: tuple[str, ...] = ()
    """Zones whose input stayed unsound and who now use their configured values."""


def stop_point(settings: ModeSettings, family: ModeFamily) -> float:
    """Return the temperature at which `settings` stops: the configured wanted value."""
    if family is ModeFamily.HEAT:
        return settings.start_at + settings.hysteresis
    return settings.start_at - settings.hysteresis


def _reshaped(
    settings: ModeSettings, family: ModeFamily, wanted: float, band: float
) -> ModeSettings:
    """Return `settings` re-derived from a wanted temperature and a band."""
    offset = settings.target - stop_point(settings, family)
    if family is ModeFamily.HEAT:
        start = wanted - band
        target = max(wanted + offset, start)
    else:
        start = wanted + band
        target = min(wanted + offset, start)
    return replace(settings, target=target, start_at=start, hysteresis=band)


def _ask(zone: Zone, family: ModeFamily, comfort: Comfort) -> tuple[float, float] | None:
    """Return the `(wanted, band)` this zone is asked for, or `None` without the duty."""
    settings = zone.settings_for(family)
    if settings is None:
        return None
    key = (zone.zone_id, family)
    wanted = comfort.wanted.get(key, stop_point(settings, family))
    return wanted + comfort.shift_for(zone.zone_id, family), comfort.band.get(
        key, settings.hysteresis
    )


def _heat_ceiling(cool_start: float, cool_stop: float, heat_band: float) -> float:
    """Return the highest wanted heating temperature that stays apart from cooling."""
    return min(cool_start - GAP, cool_stop + heat_band - GAP)


def _cool_floor(heat_start: float, heat_stop: float, cool_band: float) -> float:
    """Return the lowest wanted cooling temperature that stays apart from heating."""
    return max(heat_stop + GAP - cool_band, heat_start + GAP)


def _sound(zone: Zone) -> bool:
    """Return whether a zone's two duties are readable, in range and apart."""
    for family in (ModeFamily.HEAT, ModeFamily.COOL):
        settings = zone.settings_for(family)
        if settings is None:
            continue
        numbers = (settings.target, settings.start_at, settings.hysteresis)
        if not all(math.isfinite(number) and LOWEST <= number <= HIGHEST for number in numbers):
            return False
        # Het setpoint ligt per constructie aan de goede kant van het aanpunt
        # (`_reshaped`), dus dat hoeft hier niet nog eens.
        #
        # The setpoint sits on the right side of the switch-on point by
        # construction (`_reshaped`), so it need not be checked again here.
        if settings.hysteresis < 0:
            return False
    if zone.heat is None or zone.cool is None:
        return True
    return (
        zone.heat.start_at + zone.heat.hysteresis < zone.cool.start_at
        and zone.cool.start_at - zone.cool.hysteresis > zone.heat.start_at
    )


def _derive_zone(zone: Zone, comfort: Comfort) -> tuple[Zone, tuple[Capped, ...]]:
    """Return `zone` with the comfort applied, and what had to be capped."""
    heat_ask = _ask(zone, ModeFamily.HEAT, comfort)
    cool_ask = _ask(zone, ModeFamily.COOL, comfort)
    capped: list[Capped] = []

    if heat_ask is not None and cool_ask is not None:
        (heat_want, heat_band), (cool_want, cool_band) = heat_ask, cool_ask
        # Beide waarden kunnen vooruit zijn gegaan: de kamer verwarmen tot 24 °C
        # terwijl koelen bij 24 °C begint. De taak die het verst naar de ander toe
        # bewoog wordt afgekapt, gelijk spel gaat naar verwarmen.
        #
        # Both values may have moved: heating to 24 °C while cooling starts at
        # 24 °C. The duty that moved furthest towards the other is capped, a tie
        # goes to heating.
        assert zone.heat is not None and zone.cool is not None  # noqa: S101 - narrows the type
        heat_moved = heat_want - stop_point(zone.heat, ModeFamily.HEAT)
        cool_moved = stop_point(zone.cool, ModeFamily.COOL) - cool_want
        ceiling = _heat_ceiling(cool_want + cool_band, cool_want, heat_band)
        # Alleen wie naar de ander toe bewoog wordt afgekapt: een zone die al zo
        # geconfigureerd was blijft zoals hij was, en `_sound` beslist daarover.
        #
        # Only whoever moved towards the other is capped: a zone configured that
        # way already stays as it was, and `_sound` decides about that.
        if heat_want > ceiling and max(heat_moved, cool_moved) > 0:
            if heat_moved >= cool_moved:
                capped.append(Capped(zone.zone_id, ModeFamily.HEAT, heat_want, ceiling))
                heat_want = ceiling
            else:
                floor = _cool_floor(heat_want - heat_band, heat_want, cool_band)
                capped.append(Capped(zone.zone_id, ModeFamily.COOL, cool_want, floor))
                cool_want = floor
        heat_ask, cool_ask = (heat_want, heat_band), (cool_want, cool_band)

    heat = zone.heat
    if heat is not None and heat_ask is not None:
        heat = _reshaped(heat, ModeFamily.HEAT, *heat_ask)
    cool = zone.cool
    if cool is not None and cool_ask is not None:
        cool = _reshaped(cool, ModeFamily.COOL, *cool_ask)
    return replace(zone, heat=heat, cool=cool), tuple(capped)


def apply_comfort(config: DirectorConfig, comfort: Comfort) -> Applied:
    """Return `config` with `comfort` applied, zone by zone, never unsound.

    Een zone die er na het afkappen nog niet deugt, krijgt zijn
    geconfigureerde waarden terug; de andere zones houden wat zij vroegen. Zonder
    invoer is het resultaat de ongewijzigde configuratie.

    A zone still unsound after the capping gets its configured values back; the
    other zones keep what they asked for. Without input the result is the
    unchanged configuration.
    """
    if comfort.is_empty():
        return Applied(config)

    zones: list[Zone] = []
    capped: list[Capped] = []
    fallen_back: list[str] = []
    for zone in config.zones:
        derived, caps = _derive_zone(zone, comfort)
        if derived == zone:
            zones.append(zone)
        elif _sound(derived):
            zones.append(derived)
            capped.extend(caps)
        else:
            zones.append(zone)
            fallen_back.append(zone.zone_id)
    return Applied(replace(config, zones=tuple(zones)), tuple(capped), tuple(fallen_back))
