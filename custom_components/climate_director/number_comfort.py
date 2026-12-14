"""De gewenste temperatuur als `number`-entiteiten: per zone, huisbreed en de timer.

The wanted temperature as `number` entities: per zone, house-wide and the timer.

Eén plek om aan te draaien in plaats van drie getallen per taak in het menu
(zie `engine/comfort.py`). De waarden staan niet in de config entry: ze wijzigen
zonder herladen, en de configuratie blijft de standaard waar alles naar
terugvalt.

One place to turn instead of three numbers per duty in the menu (see
`engine/comfort.py`). The values do not live in the config entry: they change
without a reload, and the configuration stays the default everything falls
back on.

Elke entiteit leest uit `coordinator.comfort` en schrijft erin; ze houden zelf
niets bij. Een reset door de timer, de knop of een schakelaar is dus meteen in
alle entiteiten te zien.

Every entity reads from and writes into `coordinator.comfort` and keeps nothing
of its own. A reset by the timer, the button or a switch therefore shows in all
entities at once.
"""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfTime
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from .coordinator import ClimateDirectorCoordinator
from .engine import ModeFamily
from .engine.comfort import GAP, SHIFT_LIMIT, stop_point
from .entity import ClimateDirectorEntity, zone_device_info

#: Waar de gewenste temperatuur tussen mag liggen; ruimer dan wat een huis nodig heeft.
#: Between which values the wanted temperature may lie; wider than a house needs.
WANTED_MIN = 5.0
WANTED_MAX = 35.0

#: Hoeveel uur de timer maximaal mag duren.
#: The longest the timer may run, in hours.
RESET_HOURS_MAX = 48.0

#: De toestandsattributen waarmee een herstart de waarde in graden Celsius terugvindt.
#: Een `number` met temperatuurklasse toont in de eenheid van de gebruiker, dus de
#: toestand zelf zegt niets over de graden Celsius.
#:
#: The state attributes a restart uses to find the value in degrees Celsius again.
#: A `number` with the temperature class shows in the user's unit, so the state
#: itself says nothing about degrees Celsius.
ATTR_VALUE = "value_celsius"
ATTR_CONFIGURED = "configured_celsius"
ATTR_EFFECTIVE = "effective_celsius"
ATTR_CAPPED_TO = "capped_to_celsius"
ATTR_UNTIL = "lapses_at"


def _float(raw: Any) -> float | None:
    """Return `raw` as a float, or `None` when it is no usable number."""
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def resolve_restored(
    configured: float, last_value: float | None, last_configured: float | None
) -> float | None:
    """Return the value to restore, or `None` when the configuration speaks again.

    Is de configuratie sinds het bewaren veranderd, dan heeft de gebruiker in het
    menu iets nieuwers gezegd, en dat wint; hetzelfde patroon als bij de
    prioriteiten. Een bewaarde waarde gelijk aan de configuratie is geen verzoek.

    When the configuration changed since it was saved, the user said something
    newer in the menu, and that wins; the same pattern as the priorities. A saved
    value equal to the configuration is no request.
    """
    if last_value is None or last_configured is None:
        return None
    if abs(last_configured - configured) > 1e-6 or abs(last_value - configured) < 1e-6:
        return None
    return last_value


class _ZoneComfortNumber(ClimateDirectorEntity, NumberEntity, RestoreEntity):
    """Basis voor de twee getallen per zone en taak / base of the two numbers per zone and duty."""

    _family: ModeFamily

    def __init__(self, coordinator: ClimateDirectorCoordinator, zone_id: str, kind: str) -> None:
        """Set up the entity for one zone and duty."""
        super().__init__(coordinator, f"zone_{zone_id}_{self._family.value}_{kind}")
        self._zone_id = zone_id
        self._key = (zone_id, self._family)
        zone = coordinator.base_config.zone(zone_id)
        settings = zone.settings_for(self._family) if zone else None
        assert settings is not None  # noqa: S101 - only created for a duty the zone has
        self._settings = settings
        # De zone is een apparaat; de entiteitsnaam blijft kort ("Gewenst verwarmen").
        # The zone is a device; the entity name stays short ("Wanted heating").
        self._attr_device_info = zone_device_info(
            coordinator, zone_id, zone.name if zone else zone_id
        )

    def _handle_coordinator_update(self) -> None:
        """Follow the coordinator: a reset or a cap changes what this entity shows."""
        self.async_write_ha_state()


class ZoneWantedNumber(_ZoneComfortNumber):
    """Tot welke temperatuur een zone verwarmt of koelt.

    The temperature a zone heats or cools to.
    """

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 0.5
    _attr_mode = NumberMode.BOX

    def __init__(
        self, coordinator: ClimateDirectorCoordinator, zone_id: str, family: ModeFamily
    ) -> None:
        """Set up the wanted-temperature entity for one zone and duty."""
        self._family = family
        super().__init__(coordinator, zone_id, "wanted")
        self._attr_translation_key = f"zone_{family.value}_wanted"
        # Vuur voor verwarmen, sneeuwvlok voor koelen: de twee rijen zijn zo te onderscheiden.
        # A flame for heating, a snowflake for cooling: the two rows tell apart at a glance.
        self._attr_icon = "mdi:fire" if family is ModeFamily.HEAT else "mdi:snowflake"
        self._configured = stop_point(self._settings, family)

    async def async_added_to_hass(self) -> None:
        """Restore what was asked before the restart; the first decision applies it."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is None:
            return
        restored = resolve_restored(
            self._configured,
            _float(last.attributes.get(ATTR_VALUE)),
            _float(last.attributes.get(ATTR_CONFIGURED)),
        )
        if restored is not None:
            self.coordinator.comfort.wanted[self._key] = restored

    @property
    def native_min_value(self) -> float:
        """Lowest value; never above the menu value, so the request can always be cleared."""
        return min(WANTED_MIN, self._configured)

    @property
    def native_max_value(self) -> float:
        """Highest value; never below the menu value, so the request can always be cleared."""
        return max(WANTED_MAX, self._configured)

    @property
    def native_value(self) -> float:
        """Return the wanted temperature in force, before the house-wide shift."""
        return self.coordinator.comfort.wanted.get(self._key, self._configured)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the configured value, what is really used, and a cap if there is one."""
        zone = self.coordinator.config.zone(self._zone_id)
        settings = zone.settings_for(self._family) if zone else None
        effective = stop_point(settings, self._family) if settings else self._configured
        capped = next(
            (
                item
                for item in self.coordinator.comfort.capped
                if (item.zone_id, item.family) == self._key
            ),
            None,
        )
        attributes: dict[str, Any] = {
            ATTR_VALUE: self.native_value,
            ATTR_CONFIGURED: self._configured,
            ATTR_EFFECTIVE: effective,
        }
        if capped is not None:
            attributes[ATTR_CAPPED_TO] = capped.got
        return attributes

    async def async_set_native_value(self, value: float) -> None:
        """Ask for a new wanted temperature; equal to the configuration clears the request."""
        wanted = self.coordinator.comfort.wanted
        if abs(value - self._configured) < 1e-6:
            wanted.pop(self._key, None)
        else:
            wanted[self._key] = value
        self.coordinator.comfort_changed()
        self.async_write_ha_state()


class ZoneBandNumber(_ZoneComfortNumber):
    """Hoe ver een zone mag afwijken voor hij weer begint.

    How far a zone may drift before it restarts.
    """

    _attr_icon = "mdi:arrow-expand-vertical"
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = 0.0
    _attr_native_max_value = 10.0
    _attr_native_step = 0.1
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(
        self, coordinator: ClimateDirectorCoordinator, zone_id: str, family: ModeFamily
    ) -> None:
        """Set up the band entity for one zone and duty."""
        self._family = family
        super().__init__(coordinator, zone_id, "band")
        self._attr_translation_key = f"zone_{family.value}_band"
        self._configured = self._settings.hysteresis

    async def async_added_to_hass(self) -> None:
        """Restore what was asked before the restart."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is None:
            return
        restored = resolve_restored(
            self._configured,
            _float(last.attributes.get(ATTR_VALUE)),
            _float(last.attributes.get(ATTR_CONFIGURED)),
        )
        if restored is not None:
            self.coordinator.comfort.band[self._key] = restored

    @property
    def native_value(self) -> float:
        """Return the band in force."""
        return self.coordinator.comfort.band.get(self._key, self._configured)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return what a restart needs to find the value again."""
        return {ATTR_VALUE: self.native_value, ATTR_CONFIGURED: self._configured}

    async def async_set_native_value(self, value: float) -> None:
        """Ask for a new band; equal to the configuration clears the request."""
        band = self.coordinator.comfort.band
        if abs(value - self._configured) < 1e-6:
            band.pop(self._key, None)
        else:
            band[self._key] = value
        self.coordinator.comfort_changed()
        self.async_write_ha_state()


class ZoneShiftNumber(_ZoneComfortNumber):
    """Een verschuiving voor één zone, bovenop de huisbrede.

    A shift for one zone, on top of the house-wide one. Together they stay within
    `SHIFT_LIMIT`: the house at +5 and a zone at +5 still gives +5 for that zone.
    """

    _attr_icon = "mdi:thermometer-plus"
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = -SHIFT_LIMIT
    _attr_native_max_value = SHIFT_LIMIT
    _attr_native_step = GAP
    _attr_mode = NumberMode.SLIDER

    def __init__(
        self, coordinator: ClimateDirectorCoordinator, zone_id: str, family: ModeFamily
    ) -> None:
        """Set up the shift entity for one zone and duty."""
        self._family = family
        super().__init__(coordinator, zone_id, "shift")
        self._attr_translation_key = f"zone_{family.value}_shift"
        if family is ModeFamily.COOL:
            self._attr_icon = "mdi:snowflake-thermometer"

    async def async_added_to_hass(self) -> None:
        """Restore the shift that was set before the restart."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        value = _float(last.state) if last is not None else None
        if value is not None and value != 0:
            self.coordinator.comfort.zone_shift[self._key] = min(
                max(value, -SHIFT_LIMIT), SHIFT_LIMIT
            )

    @property
    def native_value(self) -> float:
        """Return the shift of this zone alone, before the house-wide one."""
        return self.coordinator.comfort.zone_shift.get(self._key, 0.0)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return what the zone really gets: house and zone together, capped."""
        comfort = self.coordinator.comfort
        total = comfort.shift.get(self._family, 0.0) + self.native_value
        return {"effective_shift_celsius": min(max(total, -SHIFT_LIMIT), SHIFT_LIMIT)}

    async def async_set_native_value(self, value: float) -> None:
        """Set a new shift for this zone; zero clears it."""
        shift = self.coordinator.comfort.zone_shift
        if value == 0:
            shift.pop(self._key, None)
        else:
            shift[self._key] = value
        self.coordinator.comfort_changed()
        self.async_write_ha_state()


class HouseShiftNumber(ClimateDirectorEntity, NumberEntity, RestoreEntity):
    """Een verschuiving voor het hele huis, bovenop de gewenste temperatuur van elke zone.

    A shift for the whole house, on top of every zone's wanted temperature.
    """

    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = -SHIFT_LIMIT
    _attr_native_max_value = SHIFT_LIMIT
    _attr_native_step = GAP
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: ClimateDirectorCoordinator, family: ModeFamily) -> None:
        """Set up the shift for one duty."""
        super().__init__(coordinator, f"{family.value}_shift")
        self._family = family
        self._attr_translation_key = f"{family.value}_shift"
        self._attr_icon = (
            "mdi:thermometer-plus" if family is ModeFamily.HEAT else "mdi:snowflake-thermometer"
        )

    async def async_added_to_hass(self) -> None:
        """Restore the shift that was set before the restart."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        value = _float(last.state) if last is not None else None
        if value is not None and value != 0:
            self.coordinator.comfort.shift[self._family] = min(
                max(value, -SHIFT_LIMIT), SHIFT_LIMIT
            )

    @property
    def native_value(self) -> float:
        """Return the shift in force."""
        return self.coordinator.comfort.shift.get(self._family, 0.0)

    async def async_set_native_value(self, value: float) -> None:
        """Set a new shift; zero clears it."""
        shift = self.coordinator.comfort.shift
        if value == 0:
            shift.pop(self._family, None)
        else:
            shift[self._family] = value
        self.coordinator.comfort_changed()
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Follow the coordinator: a reset changes what this entity shows."""
        self.async_write_ha_state()


class ComfortResetHoursNumber(ClimateDirectorEntity, NumberEntity, RestoreEntity):
    """Na hoeveel uur de gevraagde temperaturen vanzelf terugvallen; nul is nooit.

    After how many hours the temperatures asked for fall back by themselves; zero
    is never.
    """

    _attr_translation_key = "comfort_reset_hours"
    _attr_icon = "mdi:timer-sand"
    _attr_native_min_value = 0.0
    _attr_native_max_value = RESET_HOURS_MAX
    _attr_native_step = 0.5
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: ClimateDirectorCoordinator) -> None:
        """Set up the timer entity."""
        super().__init__(coordinator, "comfort_reset_hours")

    async def async_added_to_hass(self) -> None:
        """Restore the duration and the moment it lapses, so a restart does not extend it."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is None:
            return
        # Onleesbaar (`unavailable`) telt als nul: nooit vanzelf vervallen.
        # Unreadable (`unavailable`) counts as zero: never lapse by itself.
        hours = _float(last.state) or 0.0
        self.coordinator.comfort.reset_hours = min(max(hours, 0.0), RESET_HOURS_MAX)
        until = dt_util.parse_datetime(str(last.attributes.get(ATTR_UNTIL) or ""))
        if until is not None:
            self.coordinator.comfort.reset_at = until

    @property
    def native_value(self) -> float:
        """Return the number of hours, zero for never."""
        return self.coordinator.comfort.reset_hours

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return when the temperatures asked for lapse, if a timer is running."""
        until: datetime | None = self.coordinator.comfort.reset_at
        return {ATTR_UNTIL: until.isoformat() if until else None}

    async def async_set_native_value(self, value: float) -> None:
        """Set the duration; it counts from the next change."""
        self.coordinator.comfort.reset_hours = value
        self.async_write_ha_state()

    def _handle_coordinator_update(self) -> None:
        """Follow the coordinator: a change or a reset moves the lapse moment."""
        self.async_write_ha_state()
