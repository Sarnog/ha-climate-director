"""Gedeelde basis voor de entiteiten van Climate Director.

Shared base for Climate Director's entities.
"""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ClimateDirectorCoordinator


class ClimateDirectorEntity(CoordinatorEntity[ClimateDirectorCoordinator]):
    """Base entity: one device per installation, names from translations."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: ClimateDirectorCoordinator, key: str) -> None:
        """Bind the entity to its installation."""
        super().__init__(coordinator)
        entry_id = coordinator.entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=coordinator.entry.title,
            manufacturer="Sarnog",
            model="Climate Director",
            entry_type=DeviceEntryType.SERVICE,
            sw_version=coordinator.version or None,
        )


def zone_device_id(entry_id: str, zone_id: str) -> tuple[str, str]:
    """Return the device identifier of one zone.

    Eén apparaat per zone, onder het apparaat van de installatie. Zo staat de
    zonenaam in het apparaat en hoeft hij niet in elke entiteitsnaam te herhalen.

    One device per zone, under the installation's device. The zone name then lives
    in the device and does not have to repeat in every entity name.
    """
    return (DOMAIN, f"{entry_id}_zone_{zone_id}")


def zone_device_info(
    coordinator: ClimateDirectorCoordinator, zone_id: str, zone_name: str
) -> DeviceInfo:
    """Return the device a zone's entities hang off."""
    entry_id = coordinator.entry.entry_id
    return DeviceInfo(
        identifiers={zone_device_id(entry_id, zone_id)},
        name=zone_name,
        manufacturer="Sarnog",
        model="Climate Director zone",
        entry_type=DeviceEntryType.SERVICE,
        via_device=(DOMAIN, entry_id),
    )
