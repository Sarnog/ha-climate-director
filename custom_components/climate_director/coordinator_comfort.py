"""De gewenste temperatuur tijdens het draaien: toepassen en laten vervallen.

The wanted temperature while running: applying it and letting it lapse.

De entiteiten (`number.py`, `switch.py`, `button.py`) schrijven in
`coordinator.comfort`; dit onderdeel maakt daar de configuratie van waar
`decide()` mee werkt. De opgeslagen configuratie blijft onaangeroerd in
`coordinator.base_config`: wat hier vervalt, valt terug op wat de gebruiker in
het menu zette.

The entities write into `coordinator.comfort`; this part turns that into the
configuration `decide()` works with. The stored configuration stays untouched in
`coordinator.base_config`: whatever lapses here falls back on what the user set
in the menu.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

from homeassistant.util import dt as dt_util

from .coordinator_surface import CoordinatorSurface
from .engine import WorldState
from .engine.comfort import Comfort, apply_comfort

_LOGGER = logging.getLogger(__name__)


class ComfortMixin(CoordinatorSurface):
    """De gewenste temperaturen toepassen en laten vervallen.

    Applying the wanted temperatures and letting them lapse.
    """

    def refresh_comfort(self) -> None:
        """Rebuild the configuration and let the entities show the outcome."""
        self.build_comfort_config()
        self.async_update_listeners()

    def build_comfort_config(self) -> None:
        """Rebuild the configuration `decide()` uses from the base and the comfort asked.

        Publiceert niets: bij het opstarten publiceert alleen de eerste beslissing.
        Wat afgekapt is of terugviel wordt één keer gemeld, op het moment dat het
        verandert: elke ronde opnieuw zou het logboek vullen.

        Publishes nothing: at startup only the first decision publishes. What was
        capped or fell back is reported once, at the moment it changes: every round
        again would fill the log.
        """
        state = self.comfort
        applied = apply_comfort(
            self.base_config,
            Comfort(
                wanted=dict(state.wanted),
                band=dict(state.band),
                shift=dict(state.shift),
                zone_shift=dict(state.zone_shift),
            ),
        )
        self.config = applied.config
        if applied.capped != state.capped:
            for item in applied.capped:
                _LOGGER.warning(
                    "%s: wanted %s temperature %.1f for zone %s would clash with the other duty; "
                    "using %.1f",
                    self.name,
                    item.family.value,
                    item.asked,
                    item.zone_id,
                    item.got,
                )
        if applied.fallen_back != state.fallen_back:
            for zone_id in applied.fallen_back:
                _LOGGER.warning(
                    "%s: the wanted temperatures for zone %s are not usable; "
                    "using the configured values",
                    self.name,
                    zone_id,
                )
        state.capped = applied.capped
        state.fallen_back = applied.fallen_back

    def comfort_changed(self) -> None:
        """Apply a change somebody just made, restart the lapse timer, and decide again.

        De timer loopt vanaf de laatste wijziging, niet vanaf de eerste: wie nog aan
        het bijstellen is wil niet dat het halverwege vervalt. Is er niets meer dat
        afwijkt, dan is er ook niets om te laten vervallen.

        The timer runs from the last change, not the first: whoever is still
        adjusting does not want it to lapse halfway. With nothing left that differs
        there is nothing to let lapse either.
        """
        state = self.comfort
        state.reset_at = (
            dt_util.now() + timedelta(hours=state.reset_hours)
            if state.asked() and state.reset_hours > 0
            else None
        )
        self.refresh_comfort()
        self.async_request_evaluation()

    def reset_comfort(self) -> None:
        """Drop everything that was asked at run time; the configured values return."""
        state = self.comfort
        state.wanted.clear()
        state.band.clear()
        state.shift.clear()
        state.zone_shift.clear()
        state.reset_at = None
        self.comfort_changed()

    def expire_comfort(self, world: WorldState) -> None:
        """Let what was asked lapse when its time, or its moment, has come.

        Slapen en leeg zijn tellen als *overgang*: wie 's avonds om elf nog iets
        instelt terwijl het huis al slaapt, ziet dat niet meteen vervallen. Het
        vervalt de volgende keer dat het huis in slaap valt.

        Sleeping and empty count as a *transition*: whoever sets something at eleven
        in the evening while the house already sleeps does not see it lapse at once.
        It lapses the next time the house goes to sleep.
        """
        state = self.comfort
        asleep = world.asleep_since is not None
        away = self.house_is_empty(world.residents)
        went_to_sleep = asleep and state.was_asleep is False
        went_away = away and state.was_away is False
        state.was_asleep = asleep
        state.was_away = away

        if not state.asked():
            return
        now: datetime = world.now
        lapsed = (
            (state.reset_at is not None and now >= state.reset_at)
            or (state.reset_when_asleep and went_to_sleep)
            or (state.reset_when_away and went_away)
        )
        if lapsed:
            _LOGGER.info(
                "%s: the wanted temperatures lapse, the configured values return", self.name
            )
            self.reset_comfort()
