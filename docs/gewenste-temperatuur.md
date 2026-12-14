🇳🇱 [Nederlands](#gewenste-temperatuur-snel-aanpassen) | 🇬🇧 [English](#wanted-temperature-quick-adjust)

---

# Gewenste temperatuur snel aanpassen

Je hoeft niet meer door het zonemenu om te bepalen hoe warm of koel het moet zijn. Per zone en
taak (verwarmen, koelen) maakt de integratie twee entiteiten aan, plus een paar voor het hele huis:

| Entiteit | Wat het doet |
|---|---|
| `{zone} gewenste temperatuur verwarmen` | Tot welke temperatuur de zone verwarmt. Setpoint en stoppunt volgen. |
| `{zone} gewenste temperatuur koelen` | Tot welke temperatuur de zone koelt. |
| `{zone} dode band verwarmen` / `koelen` | Hoever de kamer mag zakken (of oplopen) voor hij weer begint. Standaard verborgen onder "Configuratie". |
| `Verschuiving verwarmen (hele huis)` / `koelen` | Tel er bij elke zone tegelijk graden bij op of af. Visite? Zet hem op +2. |
| `Gewenste temperaturen terugzetten na (uur, 0 = nooit)` | Optionele timer: na zoveel uur valt alles terug op het menu. 0 betekent nooit. De timer loopt vanaf de laatste wijziging. |
| `… terugzetten als iedereen slaapt` / `als iedereen weg is` | Optioneel: laat alles vervallen zodra het huis gaat slapen of leeg raakt. |
| knop `Gewenste temperaturen terugzetten` | Alles in één keer terug naar het menu. |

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

De entiteit-ID's hangen af van de naam van je installatie, de zone en de taal van Home Assistant;
zoek ze op via *Instellingen → Apparaten en services → Entiteiten* en vervang ze hieronder.

```yaml
type: entities
title: Temperatuur
entities:
  - type: section
    label: Hele huis
  - entity: number.climate_director_verschuiving_verwarmen_hele_huis
  - entity: number.climate_director_verschuiving_koelen_hele_huis
  - type: section
    label: Woonkamer
  - entity: number.climate_director_woonkamer_gewenste_temperatuur_verwarmen
  - entity: number.climate_director_woonkamer_gewenste_temperatuur_koelen
  - type: section
    label: Zolder
  - entity: number.climate_director_zolder_gewenste_temperatuur_verwarmen
  - type: section
    label: Terugzetten
  - entity: number.climate_director_gewenste_temperaturen_terugzetten_na_uur_0_nooit
  - entity: switch.climate_director_gewenste_temperaturen_terugzetten_als_iedereen_slaapt
  - entity: switch.climate_director_gewenste_temperaturen_terugzetten_als_iedereen_weg_is
  - entity: button.climate_director_gewenste_temperaturen_terugzetten
```

Voor visite zet je `Verschuiving verwarmen` op +2 (of de gewenste temperatuur van één zone hoger)
en laat je de timer of een schakelaar het later terugzetten.

---

# Wanted temperature, quick adjust

You no longer have to go through the zone menu to decide how warm or cool it should be. Per zone
and duty (heating, cooling) the integration creates two entities, plus a few for the whole house:

| Entity | What it does |
|---|---|
| `{zone} wanted temperature (heating)` | The temperature the zone heats to. Setpoint and stop point follow. |
| `{zone} wanted temperature (cooling)` | The temperature the zone cools to. |
| `{zone} heating dead band` / `cooling` | How far the room may drift before it starts again. Hidden under "Configuration" by default. |
| `Heating shift (whole house)` / `cooling` | Add or remove degrees in every zone at once. Visitors? Set it to +2. |
| `Wanted temperatures lapse after (hours, 0 = never)` | Optional timer: after this many hours everything falls back on the menu. 0 means never. It counts from the last change. |
| `Reset … when everybody sleeps` / `has left` | Optional: let everything lapse the moment the house goes to sleep or empties. |
| button `Reset wanted temperatures` | Everything back to the menu at once. |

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

Entity ids depend on your installation's name, the zone and Home Assistant's language; look them
up under *Settings → Devices & services → Entities* and replace them below.

```yaml
type: entities
title: Temperature
entities:
  - type: section
    label: Whole house
  - entity: number.climate_director_heating_shift_whole_house
  - entity: number.climate_director_cooling_shift_whole_house
  - type: section
    label: Living room
  - entity: number.climate_director_woonkamer_wanted_temperature_heating
  - entity: number.climate_director_woonkamer_wanted_temperature_cooling
  - type: section
    label: Attic
  - entity: number.climate_director_zolder_wanted_temperature_heating
  - type: section
    label: Reset
  - entity: number.climate_director_wanted_temperatures_lapse_after_hours_0_never
  - entity: switch.climate_director_reset_wanted_temperatures_when_everybody_sleeps
  - entity: switch.climate_director_reset_wanted_temperatures_when_everybody_has_left
  - entity: button.climate_director_reset_wanted_temperatures
```

For visitors set `Heating shift` to +2 (or raise one zone's wanted temperature) and let the timer
or a switch put it back later.
