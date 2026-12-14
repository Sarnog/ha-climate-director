🇳🇱 [Nederlands](#gewenste-temperatuur-snel-aanpassen) | 🇬🇧 [English](#wanted-temperature-quick-adjust)

---

# Gewenste temperatuur snel aanpassen

Je hoeft niet meer door het zonemenu om te bepalen hoe warm of koel het moet zijn. Per zone en
taak (verwarmen, koelen) maakt de integratie twee entiteiten aan, plus een paar voor het hele huis. De zone-entiteiten staan
onder het apparaat van de zone (bijvoorbeeld *Zolder*), dus de naam blijft kort. **Een zone krijgt alleen een
entiteit voor een taak die in het zonemenu aanstaat**: heeft een zone geen koelen, dan is er ook geen `Gewenst koelen`.

| Entiteit | Wat het doet |
|---|---|
| `Gewenst verwarmen` (per zone) | Tot welke temperatuur de zone verwarmt. Setpoint en stoppunt volgen. |
| `Gewenst koelen` (per zone) | Tot welke temperatuur de zone koelt. |
| `Dode band verwarmen` / `koelen` (per zone) | Hoever de kamer mag zakken (of oplopen) voor hij weer begint. Standaard verborgen onder "Configuratie". |
| `Verschuiving verwarmen` / `koelen` (per zone) | Tel er bij één zone graden bij op of af, bovenop de verschuiving van het hele huis. Handig voor zones met radiatorkleppen. |
| `Verschuiving verwarmen` / `koelen` (hele huis) | Tel er bij elke zone tegelijk graden bij op of af. Samen met de verschuiving van de zone is het maximaal ±5 °C: huis +5 en zone +5 geeft voor die zone +5, niet +10. Visite? Zet hem op +2. |
| `Terugzetten na (uren)` | Optionele timer: na zoveel uur valt alles terug op het menu. 0 betekent nooit. De timer loopt vanaf de laatste wijziging. |
| `Terugzetten bij slapen` / `Terugzetten bij weg` | Optioneel: laat alles vervallen zodra het huis gaat slapen of leeg raakt. |
| knop `Nu terugzetten` | Alles in één keer terug naar het menu. |

**Hoe het werkt.** Verwarmen stopt bij de gewenste temperatuur en begint bij gewenst min de dode
band. Koelen stopt bij de gewenste temperatuur en begint bij gewenst plus de dode band. Het
setpoint voor het apparaat blijft dezelfde afstand tot het stoppunt houden als in het menu.
Wat je in het menu instelde blijft de standaard: zonder wijziging doet de integratie precies
wat ze deed, en een wijziging in het menu wint van een eerder gevraagde waarde.

**Verwarmen en koelen blijven uit elkaar.** Vraag je verwarmen hoger dan waar koelen begint, dan
kapt de integratie het af net onder het koelpunt (minimaal 0,5 °C ertussen). De entiteit toont
dan het kenmerk `capped_to_celsius`, en er staat een waarschuwing in het logboek. Verwarmen en
koelen kunnen daardoor niet in dezelfde zone tegelijk aan. Wat dan nog niet klopt (bijvoorbeeld
een onleesbare waarde) valt voor die zone terug op het menu.

## Voorbeeld voor je dashboard

Op een `entities`-kaart toont Home Assistant de volledige naam (apparaat plus entiteit). Geef daarom elke regel een
korte `name`. De regels hebben eigen icoontjes: een vlam voor gewenst verwarmen, een sneeuwvlok voor gewenst koelen. Zet **per zone alle entiteiten** erop die je wilt zien: een zone die je niet noemt, staat er niet. Heeft een zone een taak niet aanstaan, laat dan de regels van die taak weg. Zoek
de entiteit-ID's op via *Instellingen → Apparaten en services → Entiteiten* en vervang ze hieronder. Nieuwe
installaties krijgen ID's als `number.zolder_gewenst_koelen`; bestaande installaties houden hun oude ID's, zoals
`number.climate_director_zolder_gewenste_temperatuur_koelen`.

```yaml
type: entities
title: Temperatuur
entities:
  - type: section
    label: Hele huis
  - entity: number.climate_director_verschuiving_verwarmen
    name: Verschuiving verwarmen
  - entity: number.climate_director_verschuiving_koelen
    name: Verschuiving koelen
  - type: section
    label: Woonkamer
  - entity: number.woonkamer_gewenst_verwarmen
    name: Gewenst verwarmen
  - entity: number.woonkamer_gewenst_koelen
    name: Gewenst koelen
  - entity: number.woonkamer_verschuiving_verwarmen
    name: Verschuiving verwarmen
  - entity: number.woonkamer_verschuiving_koelen
    name: Verschuiving koelen
  - type: section
    label: Zolder
  - entity: number.zolder_gewenst_verwarmen
    name: Gewenst verwarmen
  - entity: number.zolder_gewenst_koelen
    name: Gewenst koelen
  - entity: number.zolder_verschuiving_verwarmen
    name: Verschuiving verwarmen
  - entity: number.zolder_verschuiving_koelen
    name: Verschuiving koelen
  - type: section
    label: Slaapkamer
  - entity: number.slaapkamer_gewenst_verwarmen
    name: Gewenst verwarmen
  - entity: number.slaapkamer_gewenst_koelen
    name: Gewenst koelen
  - entity: number.slaapkamer_verschuiving_verwarmen
    name: Verschuiving verwarmen
  - entity: number.slaapkamer_verschuiving_koelen
    name: Verschuiving koelen
  - type: section
    label: Terugzetten
  - entity: number.climate_director_terugzetten_na_uren
    name: Terugzetten na (uren)
  - entity: switch.climate_director_terugzetten_bij_slapen
    name: Terugzetten bij slapen
  - entity: switch.climate_director_terugzetten_bij_weg
    name: Terugzetten bij weg
  - entity: button.climate_director_nu_terugzetten
    name: Nu terugzetten
```

Voor visite zet je `Verschuiving verwarmen` op +2 (of de verschuiving of gewenste temperatuur van één zone hoger)
en laat je de timer of een schakelaar het later terugzetten.

---

# Wanted temperature, quick adjust

You no longer have to go through the zone menu to decide how warm or cool it should be. Per zone
and duty (heating, cooling) the integration creates two entities, plus a few for the whole house:

| Entity | What it does |
|---|---|
| `Wanted heating` (per zone) | The temperature the zone heats to. Setpoint and stop point follow. |
| `Wanted cooling` (per zone) | The temperature the zone cools to. |
| `Heating dead band` / `Cooling dead band` (per zone) | How far the room may drift before it starts again. Hidden under "Configuration" by default. |
| `Heating shift` / `Cooling shift` (per zone) | Add or remove degrees in one zone, on top of the house-wide shift. Handy for zones with radiator valves. |
| `Heating shift` / `Cooling shift` (whole house) | Add or remove degrees in every zone at once. Visitors? Set it to +2. House and zone shift together are capped at ±5 °C: house +5 and zone +5 gives +5 for that zone, not +10. |
| `Reset after (hours)` | Optional timer: after this many hours everything falls back on the menu. 0 means never. It counts from the last change. |
| `Reset when sleeping` / `Reset when away` | Optional: let everything lapse the moment the house goes to sleep or empties. |
| button `Reset now` | Everything back to the menu at once. |

**How it works.** Heating stops at the wanted temperature and starts at wanted minus the dead
band. Cooling stops at the wanted temperature and starts at wanted plus the dead band. The
appliance setpoint keeps the same distance to the stop point as in the menu. What you set in the
menu stays the default: without a change the integration does exactly what it did, and a change in
the menu beats a value asked for earlier.

**Heating and cooling stay apart.** Ask heating higher than where cooling starts and the
integration caps it just below the cooling point (at least 0.5 °C in between). The entity then
shows the attribute `capped_to_celsius`, and a warning goes into the log. Heating and cooling can
therefore never run in the same zone at once. Whatever is still unsound after that (an unreadable
value, for instance) falls back on the menu for that zone.

## Example for your dashboard

On an `entities` card Home Assistant shows the full name (device plus entity), so give every row a short `name`. The rows have their own icons: a flame for wanted heating, a snowflake for wanted cooling. Add
**every entity you want to see for each zone**: a zone you leave out is not on the card. If a duty is off for a zone, leave out that duty's rows. Look the entity ids up under
*Settings → Devices & services → Entities* and replace them below. New installations get ids like
`number.attic_wanted_cooling`; existing installations keep their old ids, such as
`number.climate_director_zolder_wanted_temperature_cooling`.

```yaml
type: entities
title: Temperature
entities:
  - type: section
    label: Whole house
  - entity: number.climate_director_heating_shift
    name: Heating shift
  - entity: number.climate_director_cooling_shift
    name: Cooling shift
  - type: section
    label: Living room
  - entity: number.living_room_wanted_heating
    name: Wanted heating
  - entity: number.living_room_wanted_cooling
    name: Wanted cooling
  - entity: number.living_room_heating_shift
    name: Heating shift
  - entity: number.living_room_cooling_shift
    name: Cooling shift
  - type: section
    label: Attic
  - entity: number.attic_wanted_heating
    name: Wanted heating
  - entity: number.attic_wanted_cooling
    name: Wanted cooling
  - entity: number.attic_heating_shift
    name: Heating shift
  - entity: number.attic_cooling_shift
    name: Cooling shift
  - type: section
    label: Bedroom
  - entity: number.bedroom_wanted_heating
    name: Wanted heating
  - entity: number.bedroom_wanted_cooling
    name: Wanted cooling
  - entity: number.bedroom_heating_shift
    name: Heating shift
  - entity: number.bedroom_cooling_shift
    name: Cooling shift
  - type: section
    label: Reset
  - entity: number.climate_director_reset_after_hours
    name: Reset after (hours)
  - entity: switch.climate_director_reset_when_sleeping
    name: Reset when sleeping
  - entity: switch.climate_director_reset_when_away
    name: Reset when away
  - entity: button.climate_director_reset_now
    name: Reset now
```

For visitors set `Heating shift` to +2 (or raise one zone's shift or wanted temperature) and let the timer
or a switch put it back later.
