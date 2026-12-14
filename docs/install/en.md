# Climate Director — Installation Guide (English)

[![Buy me a coffee on Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)

This guide explains step by step how to install and configure Climate
Director. Simply follow the steps from top to bottom; each step builds on the
one before it.

## Contents

- [What is Climate Director](#what-is-climate-director)
- [What you need](#what-you-need)
- [Step 1 — Installing](#step-1--installing)
- [Step 2 — Adding the integration](#step-2--adding-the-integration)
- [The main menu](#the-main-menu)
- [Step 3 — General settings](#step-3--general-settings)
- [Step 4 — Zones](#step-4--zones)
- [Step 5 — Sources](#step-5--sources)
- [Step 6 — Air conditioning circuits](#step-6--air-conditioning-circuits)
- [Step 7 — Shared heat sources](#step-7--shared-heat-sources)
- [Step 8 — Exclusive groups](#step-8--exclusive-groups)
- [Step 9 — Quiet windows](#step-9--quiet-windows)
- [Step 10 — Residents](#step-10--residents)
- [Step 11 — Doors and windows](#step-11--doors-and-windows)
- [Step 12 — Save and close](#step-12--save-and-close)
- [What you get in Home Assistant](#what-you-get-in-home-assistant)
- [The switches and buttons](#the-switches-and-buttons)
- [Actions](#actions)
- [Setting the wanted temperature](#setting-the-wanted-temperature)
- [Pre-conditioning](#pre-conditioning)
- [An override with a duration](#an-override-with-a-duration)
- [Watching a timed override on the dashboard](#watching-a-timed-override-on-the-dashboard)
- [Taking charge yourself](#taking-charge-yourself)
- [Judging a shadow run](#judging-a-shadow-run)
- [Blueprints and notifications](#blueprints-and-notifications)
- [Troubleshooting](#troubleshooting)
- [Known limitations](#known-limitations)
- [Use cases](#use-cases)
- [Interface glossary](#interface-glossary)
- [Languages](#languages)
## What is Climate Director

Climate Director is a Home Assistant integration that steers existing climate
appliances. It owns no hardware itself: it conducts the `climate` entities you
already have — a gas boiler, a heat pump, air conditioners. At every moment it
computes one coherent end state for the whole house and turns that into service
calls.

**Shadow mode is on by default.** The integration then computes every decision
and shows what it would have done, but steers nothing. That lets you run it
alongside your existing automations for weeks, and switch over only once you
trust it.

Three concepts form the foundation:

| Concept | Meaning |
|---|---|
| **Zone** | A room. Describes *what you want*: target temperature, when heating or cooling may start, and in which season. |
| **Source** | An appliance able to serve a zone, with a duty (heating, cooling or both), a preference order and an outdoor-temperature window. |
| **Air conditioning circuit** | One outdoor unit and the indoor units on it. Describes *what is technically possible at once*. |

The rule of thumb for a shared outdoor unit: all indoor units on one circuit
carry the same duty — heating, cooling, off, or fan-only. Two indoor units on
one outdoor unit therefore cannot have one heating while the other cools.
Climate Director knows which units belong together and resolves that conflict
for you.

## What you need

| Entity | Required | What for |
|---|---|---|
| One `climate.*` per zone | **yes** | without an appliance there is nothing to steer |
| One temperature sensor per zone | **yes** | without a reading the integration cannot tell too cold from too warm; a `climate.*` with `current_temperature` will do |
| `sensor.*` or `weather.*` outdoor temperature | no | only needed to set limits on outdoor temperature — gas below 3 °C, heat pump above it, say |
| `weather.*` or `sensor.*` precipitation | no | only when precipitation may lift the open-a-window bound |
| `person.*` or `device_tracker.*` per resident | yes, once you configure residents | otherwise that resident can never be home |
| A sleep sensor per resident | no | without one nobody ever counts as asleep |
| `binary_sensor.*` presence per zone | only when a zone runs on *the room itself* | then it is the only gate the zone has |
| `binary_sensor.*`, `cover.*` or `sensor.*` door, window or skylight | no | suspends the attached zones while it is open |
| `calendar.*` | no | switches the holiday schedule on by itself; works only with a keyword |
| A season entity | no | only if you do not want the season derived from the month |

You need to create no helpers for any of this. The integration makes all its
switches and controls itself.

**Units:** the integration follows Home Assistant's unit system. You need to
convert nothing: readings and setpoints appear in the unit you configured in
Home Assistant.

An entity that names its own unit is read in that unit — a sensor through
`unit_of_measurement`, a weather source through `temperature_unit`. That is
exactly what you need for a sensor without `device_class: temperature`: Home
Assistant does not convert that one itself.

## Step 1 — Installing

**Minimum version:** Home Assistant **2025.3** or newer. The integration adds
its entities through `AddConfigEntryEntitiesCallback`, an API available since
2025.3.

**Through the Marketplace** (Home Assistant 2026.11 or newer, recommended):

1. Go to **Settings → Marketplace**.
2. Select **Add from link** in the top right.
3. Enter `Sarnog/ha-climate-director` and select **Add**. The first time, the
   Marketplace asks you to connect GitHub; that is needed for custom
   repositories. If it asks for the type, choose **Integration**.
4. Open the repository, install **Climate Director**, and restart Home Assistant.

**Through HACS** (Home Assistant older than 2026.11):

1. Open HACS.
2. Go to the three dots in the top right and choose **Custom repositories**.
3. Add this URL, with category **Integration**:

   ```
   https://github.com/Sarnog/ha-climate-director
   ```

4. Search HACS for **Climate Director**, install it, and restart Home Assistant.

**Manually:**

1. Download or clone this repository.
2. Copy the `custom_components/climate_director` folder into the
   `custom_components` folder of your Home Assistant configuration.
3. Restart Home Assistant.

## Step 2 — Adding the integration

1. Go to **Settings → Devices & services → Add integration**.
2. Find **Climate Director** and pick it.
3. Give the installation a **name**. That name becomes the title and precedes
   the name of every entity the integration creates.
4. Leave **Shadow mode** on. That way you watch along first before anything is
   actually steered.
5. Save. The installation appears on the **Integrations** tab.

Everything after that is built up under **Configure** on this integration.

## The main menu

Under **Configure** you find the main menu, in this order:

| Menu | What for |
|---|---|
| **General settings** | outdoor temperature, season, gates, windows, calendars, shadow mode |
| **Zones and sources** | per room: temperature, switch-on and switch-off points, and the appliances belonging to it |
| **Air conditioning circuits** | which indoor units share one outdoor unit |
| **Shared heat sources** | a boiler or heat pump several rooms draw on |
| **Exclusive groups** | appliances that may never run together |
| **Quiet windows** | hours in which the director starts nothing of its own accord |
| **Residents** | who is home, who is asleep, and everyone's schedule |
| **Doors and windows** | which openings silence which zones |
| **✅ Save and close** | only here is everything actually stored |

Two things make the menu pleasant:

- Every screen ends in **When you are done here**, with the choice *Keep these
  changes and go back* or *Discard and go back*.
- Every picker carries a **← Back to the main menu** row.

So nothing traps you. Going back always works, even with a half-filled screen —
what you typed is then thrown away. And **nothing** is stored until you pick
**Save and close** in the main menu.

## Step 3 — General settings

| Setting | What it does |
|---|---|
| **Outdoor temperature sensor** | feeds every outdoor limit. Without a sensor every limit counts as not met and the installation stands still |
| **Outdoor dead band** | how many degrees a running duty may carry on past its outdoor bound before it changes over; 0.5 by default, zero switches it off |
| **Heating system** | *Central* or *Per zone*, see below |
| **Season source** | where the season comes from: the month, an entity, or pinned to summer/winter |
| **Season entity** | only needed when the source is set to *entity*; the built-in `season.*` entity can be picked too. With the source on *entity* and none chosen, the screen refuses to save: the season then stays unknown and every duty with a season restriction does nothing |
| **Hemisphere** | which months count as summer when the season comes from the month: northern April–September, southern October–March |
| **Somebody home must be awake** | on = the house waits for somebody home *and* awake; off = sleep does not count |
| **A resident's schedule must be open** | on = the house waits for the first schedule window; off = presence alone decides |
| **Holiday calendars** | which calendars may announce a holiday; several allowed |
| **Word that marks a holiday** | the keyword an event must carry; empty = calendars are ignored |
| **Maximum pre-conditioning time (minutes)** | the ceiling on a single request; default 120 minutes |
| **Guest mode from** | the start of the window in which guest mode applies; both empty = all day |
| **Guest mode until** | the end of that window; both empty = all day |
| **Guest mode days** | on which weekdays that window applies; empty = every day |
| **Report a zone stuck after (minutes)** | after how many minutes of waiting a zone counts as stuck; 0 switches the sensor off |
| **Precipitation source** | a `weather.*` or `sensor.*` entity that says whether precipitation falls; empty = the precipitation rule does not take part |
| **States that count as precipitation** | which states of that entity mean precipitation; rain, snow and hail by default |
| **How long precipitation keeps counting (minutes)** | grace period after the precipitation stops; 15 minutes by default |
| **Shadow mode** | on = compute everything, steer nothing |

### Energy and costs

Compare what a kWh of heat costs from gas and from the air conditioners. Give power and gas each a fixed price or a
sensor, and fill in the COP curve to switch the comparison on. With Switch on cost the cheapest source also really
picks which appliance heats; without it the *Cheapest heat source* sensor only watches.

| Setting | What it does |
|---|---|
| **Power price entity** | the current price of a kWh of power, for example from a dynamic contract; takes precedence over the fixed price while the sensor reads a number |
| **Fixed power price (per kWh)** | fixed price per kWh of power; counts when there is no sensor or the sensor reads nothing; 0 = not set |
| **Feed-in price entity** | the price you get for a kWh fed back; counts as the power price during a solar surplus; with the fixed feed-in price empty too = always the power price |
| **Fixed feed-in price (per kWh)** | fixed payment per kWh fed back; counts when there is no sensor or the sensor reads nothing; 0 = not set |
| **Solar surplus sensor** | solar surplus in kW (above 0.1 = surplus, and it keeps counting for 15 minutes); empty = never a surplus |
| **Gas price entity** | the current price of a m³ of gas, for example from a dynamic contract; takes precedence over the fixed gas price while the sensor reads a number |
| **Fixed gas price (per m³)** | fixed price per m³ of gas, all in; counts when there is no sensor or the sensor reads nothing; with neither, the sensor is not created |
| **Calorific value of gas (kWh per m³)** | heat per m³ of gas; 9.77 by default |
| **Boiler efficiency (0 to 1.2)** | how much of that heat reaches the radiators; 0.9 by default |
| **COP curve of the air conditioners** | points `outdoor temperature:COP` separated by commas, for example `-5:2.8, 7:3.8, 15:4.5`; empty = the sensor is not created |
| **Switch on cost** | on = the cheapest source picks whether gas or the air conditioner heats, in every zone with both a gas and an electric source; off = watching only |
| **Season lock** | on = in summer the director always picks the air conditioner for heating, gas stays the fallback; off = cost and cold limit decide all year |
| **Cold limit** | below this outdoor temperature gas always heats; empty = no cold limit; 2 °C by default |
| **Margin before switching (%)** | how many percent cheaper the other source must be before it switches; 10 by default |

### Precipitation sets the outdoor bound aside

A zone's outdoor bound is a thrift rule with an assumption under it: if it is
nicer outside than in, you are better off opening a window than switching the
air conditioner on. When precipitation falls that window stays shut, so
nothing happens, while the room stays too warm or too cold.

Set a **precipitation source** to fix that. For as long as it reports
precipitation, Climate Director skips the **per-zone outdoor bound** — exactly
as a pre-conditioning request does. The dead band, the season and the
**per-source** outdoor bound keep applying; those still pick the appliance. The
grace period sees to it that a five-minute shower does not make the regulation
bounce. Without a source the precipitation rule does not take part.

A room without windows gains nothing from it. There, switch the zone's
**Precipitation does not lift the open-a-window rule** on, and the outdoor
bound keeps applying even while precipitation falls.

### Heating system: central or per zone

| Choice | What it means | How you fill it in |
|---|---|---|
| **Central** | One heat source for the whole house. Switching on for one room warms the rest along with this one. Think of a single smart thermostat, with or without radiator knobs. | Put the **same** thermostat as a source under every zone |
| **Per zone** | Each part of the house can get its heat separately, through a zone valve or a heat source of its own. | Give each zone its **own** valve or appliance as a source; if there is one shared boiler, add it as a shared heat source |

Smart radiator knobs alone are not zoning: the house still has one circuit and
one heat source that switches on or off for everyone at once. Choose **Central**
then. One boiler with three zone valves is **Per zone**.

This setting changes nothing about who may run. It records what your
installation is, so the configuration check can warn you when your setup does
not match.

## Step 4 — Zones

A zone is a room. Per zone you set:

| Setting | What it does |
|---|---|
| **Name** | the label that appears everywhere |
| **Indoor temperature sensor** | what the dead band works from; a `climate.*` measuring itself will do |
| **Precedence on a shared outdoor unit** | how strongly this zone claims a shared outdoor unit; **lower wins**. On one circuit no number may appear twice |
| **What decides whether this zone runs** | *the household* (schedule, sleep, somebody home) or *the room itself* (only the presence sensor) |
| **Presence sensor for this zone** | the sensor that says the room is occupied |
| **State meaning occupied** | the state that sensor reports as occupied |
| **Keep counting as occupied for (seconds)** | the margin that absorbs flickering detectors |
| **Precipitation does not lift the open-a-window rule** | on for a room without windows; there the outdoor bound keeps applying even while precipitation falls |
| **Follows the cost control** | off = this zone does nothing with cost and the outdoor windows of its sources decide; on by default |
| **Own cold limit** | below this outdoor temperature gas always heats in this zone; empty = the cold limit of the energy settings |
| **This zone may heat** | off = this room is never heated |
| **Target temperature for heating** | the setpoint handed to the appliance once heating runs — not the start point |
| **Start heating at** | heating starts at this indoor temperature or below |
| **Heating dead band** | how far above the start point heating stops |
| **Only heat below this outdoor temperature** | above it heating stays off; empty = no limit |
| **This zone may cool** | off = this room is never cooled |
| **Target temperature for cooling** | the setpoint handed to the appliance once cooling runs |
| **Start cooling at** | cooling starts at this indoor temperature or above |
| **Cooling dead band** | how far below the start point cooling stops |
| **Only cool above this outdoor temperature** | below it cooling stays off; empty = no limit |
| **Only cool in summer** | ties cooling to the season from the general settings |

### How the dead band works

Switching on and off happen at two different temperatures, so an appliance
cannot chatter on a tenth of a degree:

- heating starts at `indoor ≤ start point` and stops at `indoor ≥ start point + band`;
- cooling starts at `indoor ≥ start point` and stops at `indoor ≤ start point − band`.

The start point counts as reached, the stop point as passed. One degree of band
is a sensible start.

When a duty stops because the room is at temperature, the **What was decided**
notice says exactly that. When an outdoor bound holds a duty back, the notice
names that duty: *it is too warm outside to heat* with **Only heat below this
outdoor temperature**, and *it is too cold outside to cool* with **Only cool
above this outdoor temperature**.

### What the screen refuses

Four things are refused on saving, because each produces a zone that is there
but never does anything:

- an **empty name** — the name settles the internal id of a new zone;
- a **target on the wrong side of the start point** — the appliance is then set
  to a temperature it need do nothing for;
- **bands that touch or overlap**: the heating stop point sits at or above the
  cooling start point, or the cooling stop point at or below the heating start
  point — the room would then heat and cool by turns;
- the zone set to **the room itself without a presence sensor**, or a zone that
  **may neither heat nor cool**.

### Household or the room itself

- **The household** (default): schedule, sleep and somebody-home all count. Set
  a presence sensor as well and it acts as an extra condition: the household
  must allow it **and** the room must be occupied.
- **The room itself**: schedule, sleep and somebody-home are skipped. Only the
  presence sensor decides. This requires a presence sensor, or the zone can
  never run.

That way one room can run on the schedule and another on presence.

## Step 5 — Sources

A source is an appliance able to serve the zone. Once you have saved a zone,
you pick its sources straight away.

| Setting | What it does |
|---|---|
| **Name** | a name of your own for this source; empty = the picker names the appliance itself |
| **Climate entity** | the appliance itself |
| **What this appliance can do** | heating only, cooling only, or both. A boiler is *heating only* |
| **Energy source of this appliance** | gas or electric, for the cost comparison; empty = the outdoor window decides, as ever |
| **Start this appliance automatically** | off leaves it alone, see below |
| **Order within this zone** | which source is preferred; **lower wins** |
| **Use from this outdoor temperature** | the lower bound; included in the range |
| **Use up to this outdoor temperature** | the upper bound; excluded from the range |
| **Zones this appliance also serves** | the rooms it heats or cools along with this one the moment it runs; empty = this zone only |
| **Wait this long before taking over (minutes)** | how long a source in that area must already have been unreachable; five minutes by default, zero is at once |

### Outdoor bounds: half open

The lower bound belongs to the window, the upper one does not. Two adjacent
sources thereby cover the whole scale, with no gap and no overlap.

Want gas below 3 °C and the air conditioner above it? Then do **not** put the
boundary at 3.0:

| Boundary | 2.9 °C | 3.0 °C | 3.1 °C |
|---|---|---|---|
| both at `3.0` | gas | **air conditioner** | air conditioner |
| both at `3.1` | gas | **gas** | air conditioner |

Set the boundary the same on **every** source, and never differently —
otherwise an overlap appears in which both are allowed.

### When a source drops out: the area is taken over

Fill in **Zones this appliance also serves** for an appliance warming or cooling
more than one room — a boiler with radiators throughout the house is the ordinary
case. Leaving it empty means *this zone only*, which is exactly what happened
before this setting existed; an installation that leaves the field empty notices
nothing.

With an area filled in, this happens the moment a source in that area becomes
unreachable:

- **this appliance takes the duty over**, and its outdoor window does not stop
  it. The boiler/heat-pump split simply stays, but it is no longer a reason to
  leave a house standing cold;
- **nothing else in that area heats or cools** while this appliance runs. The
  appliances that stand down report `shared_source_took_over`. An appliance you
  switched on yourself goes off too — here it is in the way of physics rather
  than of an outdoor unit;
- **no room in the area slides on to its next source.** Otherwise an electric
  heater sits burning in a room the boiler is already warming.

The room whose source dropped out keeps reporting what is really the matter: the
*on stand-in* sensor comes on and the reason names the unreachable appliance. A
broken thermostat therefore stays visible instead of being papered over.

**Wait this long before taking over** counts from the moment the appliance became
unreachable, so an integration blinking on and off does not fire the burner every
few minutes. Five minutes is the default, zero takes over at once — and so does a
moment that cannot be read, right after a restart for instance.

An appliance with **Start this appliance automatically** off does not count
as a trigger here: the director would never have started it itself, so when
it becomes unreachable nothing is lost and nobody takes anything over. A
hand-operated bedroom air conditioner that gets unplugged therefore does not
put the whole house on gas.

### An appliance you switch on yourself

Turn **Start this appliance automatically** off for an appliance you operate by
hand (an air conditioner in a bedroom without a presence sensor, say). The
director:

- **never switches it on**, however cold or warm that room gets;
- **leaves it as you set it**;
- **switches it off only** when it runs a duty the shared outdoor unit cannot
  allow.

If a duty can only be done by such an appliance, the integration reports that
once under *Repairs*. Confirm the notice and it stays away — across restarts
too. If the zone later gains a new hand-operated duty, one fresh notice
follows.

## Step 6 — Air conditioning circuits

Only needed when indoor units share an outdoor unit. If every unit has its own,
leave this empty.

| Setting | What it does |
|---|---|
| **Name** | a label to tell circuits apart |
| **Indoor units** | which `climate.*` entities hang on this outdoor unit. Include units the director does not manage: they claim the compressor too |
| **Can heat and cool at the same time** | off for an ordinary multi-split; on for a single split or three-pipe VRF with heat recovery |
| **Conflict policy** | who wins when two rooms want opposing duties |
| **A zone that loses may circulate air** | on = the loser goes to `fan_only` instead of off, but only when the unit knows that mode; otherwise it goes off |
| **Pause when swapping duty (seconds)** | how long everything is off before the changeover |
| **Minimum run before swapping duty (seconds)** | how long a duty must have run before the other may take over |
| **Rest before a unit may restart (seconds)** | only ever delays starting, never stopping; default 180 seconds |
| **Maximum units running at once** | the capacity limit of the outdoor unit; empty = no cap |

### Conflict policies

| Policy | Behaviour |
|---|---|
| **Priority** (default) | the zone with the lowest priority number wins |
| **First come** | the duty already running keeps the circuit; a new request waits |
| **Demand** | the largest deviation from the setpoint wins |
| **Season** | the season dictates the duty; anything opposing it stands down |

### Precedence, from the circuit

Save a circuit and you land on **Priorities on this circuit**: the zones sitting
on this outdoor unit, in the order they currently win in, with their number
behind them. Pick one to change its precedence. The field is called
**Precedence on this circuit**.

That is the **same field** as *Precedence on a shared outdoor unit* on the zone
screen — two ways in, one setting, so the two can never disagree. Here you
simply see at once who stands against whom. Two zones on one circuit may not
share a number; the screen refuses that.

## Step 7 — Shared heat sources

A boiler or heat pump several rooms draw on through their own valves. Leave
this empty when the system fires its own burner as soon as a valve asks.

| Setting | What it does |
|---|---|
| **Name** | a label to tell heat sources apart |
| **Climate entity** | the boiler or heat pump itself; must not also be a zone's source, or it would receive two commands |
| **Zones it serves** | empty = every room |
| **Fixed target temperature** | empty = it follows the warmest target among the rooms asking |

The heat source runs while any room it serves is being heated, and stops once
none is.

## Step 8 — Exclusive groups

Want two appliances to run **never** at the same time — a gas boiler and a heat
pump, say? Do not entrust that to the outdoor bounds alone. One value left
behind is enough to have them fire together. Put them in an exclusive group
instead: of the appliances in one group only one ever runs.

A **Group** is the name you give such a group, and **Appliances in this group**
lists the appliances in it. Mind what a group means: **one** appliance from the
group at a time. If you want
the gas boiler to stay out of every air conditioner's way, while two air
conditioners on the same circuit may still cool together, make one group per
pair — gas with the one, gas with the other.

A group is about the **appliance**, not about the room. If the same boiler
sits under three rooms you only have to tick it once - wherever you pick it
from, it counts everywhere. And two rooms asking for that same boiler are not in
each other's way: that is one appliance running.

A group also binds appliances you switch on yourself: when another member of the
group gets its turn, the hand-operated appliance goes off. And the other way
round: when such an appliance is already running it occupies the group, and
another member waits.

## Step 9 — Quiet windows

Hours in which the director **starts nothing of its own accord**. Coming home at
eleven at night when you are about to turn in need not fire the boiler.

It is a brake on **starting**, not on continuing:

- whatever already runs stays regulated;
- switch something on yourself and it is picked up;
- whoever was already home when the window began is not silenced: they keep
  the house going, even with an appliance that was off. Whoever comes home to an
  empty house after the beginning stays quiet until the window has passed.

Windows may cross midnight and carry weekdays. A household turning in at nine on
weekdays and at eleven at weekends sets two:

| Quiet from | Quiet until | Days this applies |
|---|---|---|
| 21:00 | 09:00 | Mon Tue Wed Thu Sun |
| 23:00 | 09:00 | Fri Sat |

Set no windows and the brake does not apply.

Every window also carries a **This is a holiday window** tick. Such a window
applies only while the holiday schedule is on, and then replaces the ordinary
ones; its days of the week are ignored. Set none at all and a holiday counts as
a Saturday.

## Step 10 — Residents

Leave this empty for a building where nobody is tracked; the presence gates are
then skipped instead of blocking everything forever.

| Setting | What it does |
|---|---|
| **Name** | a label to tell residents apart |
| **Presence sensor** | usually a `person.*`; says whether this resident is home |
| **Sleep sensor** | when this resident is asleep; empty = sleep is not tracked |
| **State meaning asleep** | the state the sleep sensor reports when asleep |
| **Sleep sensor counts from** | the start of the hours in which that sensor means anything; both empty = around the clock |
| **Sleep sensor counts until** | the end of those hours; both empty = around the clock |
| **Sleep window days** | the days that window applies on; empty = every day |
| **Sleeping in until** | how late the sleep sensor still counts in the morning; empty = the sleep window is the whole story |
| **Mornings you may sleep in** | the mornings themselves, not the evenings before; empty = every day |
| **Sleep in on holidays too** | on = applies on every day your holiday calendar marks |
| **Wait for this sleeper until** | how late this resident holds the house back while asleep; empty = they hold nobody back |
| **Days that waiting applies** | the days that deadline applies on; empty = every day |
| **Wait for this sleeper on holidays too** | off = the days above are read literally; on = the time applies on every holiday |
| **Getting up only starts the house from** | before this time this resident does not count as awake and getting up does not start the house; never on a holiday; empty = getting up always starts it |
| **Days on which getting up does not start the house** | which days that time applies on; empty = every day |

### Sleeping in, and why that is not simply a longer sleep window

The sleep window does two jobs at once: it says when "phone on the charger"
means somebody is in bed, and it thereby switches the house off in the evening
once everybody who is home has turned in.

Stretch that window to one in the afternoon and the charger counts as sleep on
an ordinary Wednesday too: whoever comes home at ten, or is working from home,
gets a cold house. Cut the window back to the weekend only and nothing switches
the house off at night on a working day, so it burns on until somebody leaves.

That is why sleeping in lives on its own. The sleep window stays the night - for
most people something like 21:00-08:00, every day. *Sleeping in until* stretches
only the morning, on the mornings you tick. Mind that difference: a sleep window
runs past midnight and therefore hangs on the day it starts, but sleeping in
hangs on the morning itself. Sleeping in on Saturday is Saturday.

With the **Sleep in on holidays too** tick it applies on every day your holiday
calendar marks. You put *holiday* in your calendar and sleeping in follows along,
without switching anything anywhere.

Sleeping in and the *wake deadline* do different work and complement each other:
sleeping in says how long the sleep sensor is believed, the deadline how long the
house waits for a sleeper. If you both sleep on, the house stays off until the
first person really gets up - the deadline then does nothing, since there is
nobody to wait for.

### Coming home is not sleeping

The sleep sensor knows getting up, not coming home. Walk in with your phone still
on the car charger and that reading is older than your arrival, so it says
nothing about now. The integration therefore only counts a sleep reading that
postdates the arrival: whoever comes in is awake, until they put their phone back
on the charger at home.

### Waiting for the last sleeper

Without a deadline the house starts the moment the first resident is up. Fill
one in and the house waits: with somebody up while this resident is still asleep
at home, nothing happens. Past the time you filled in the waiting lapses, and
the house follows whoever is up.

Two residents who both fill in 11:00 for Saturday and Sunday therefore get: one
is up at 10:00 and nothing happens; if the other wakes at 10:30 it starts at
10:30; if they sleep on it starts at 11:00. It works both ways round - which of
the two sleeps in makes no difference.

The waiting belongs to the morning, not to the evening before. It only begins
once everybody at home has been to bed: when one resident turns in at eleven
while the other is still up, the house simply carries on for whoever is up, past
midnight too. When that moment is unknown, for instance after a restart while
somebody was up, the house waits for nobody that morning. **Wait for this sleeper
until** does this by itself; there is nothing extra to set.

A resident at home without a sleep sensor never sleeps, and a house with one never
goes to sleep: it waits for nobody in the morning, and the brake **Getting up only
starts the house from** does nothing then.

This stands apart from the schedule. A schedule also says when the house should
go *off* again; this time only says when you need no longer wait for somebody.
While everybody home is asleep the house stays off - that is the sleep gate, not
this time, so the house only starts once the first person really gets up.

**A holiday does not count as a Saturday here**, unlike in the schedules. One
person's holiday is another's working day: were a school holiday to count as a
Saturday, the late riser would hold the house up while the other was working
from home. So the days here mean literally what they say. Whoever wants to be
waited for on a weekday off as well ticks *Wait for this sleeper on holidays
too*; the time then applies on every holiday, whatever the weekday. A holiday
Saturday stays a Saturday either way.

Mind the sleep window: with the deadline falling outside it, this resident no
longer counts as asleep at that moment anyway and holds nobody back. So let the
sleep window run on past the deadline.

### Getting up early without starting the house

Whoever gets up at a quarter to six on a working day and leaves at half past six
need not start the house. Fill in **Getting up only starts the house from** for
that resident, for instance 07:00, and Monday to Friday under **Days on which getting up
does not start the house**. Getting up before that, they do not count as awake
yet. With nobody else up, the house stays off, with the reason *whoever gets up
early does not start the house yet*. When somebody else without this brake gets
up, the house simply starts.

It is a brake on **starting**, just like the quiet window: a zone already running
keeps running. On a holiday the brake never applies, so there is no tick for it.
Whoever is still up late in the evening is not getting up as long as this resident
has a sleep window: the brake then only applies after a night in which everybody at
home has been to bed. Without a sleep window the sleep sensor counts around the clock,
and then the brake also brakes whoever is still up after midnight on the brake's days.
Inside the guest window
the brake does not apply either, and a pre-conditioning request always lets the
house start.

### Starting by hand

When you switch an appliance on yourself while its zone still waits for the last
sleeper, on the rise brake or on the quiet window, the director takes that room
over: it regulates it on indoor and outdoor temperature, switching off and on
again, until the waiting is over by itself. That works at the appliance itself
and with the *Start by hand* button per zone.

Only those three brakes step aside. The master switch, an open window, the
outdoor bounds, the season, short-cycle protection and the circuits keep
applying. A shared boiler starts every zone it serves; an appliance with *Start
this appliance automatically* off does not count, since the director never
switches that on. In a zone that waits on nothing the button does nothing. The
hand start also lapses on sleep, an empty house or the next day. If the sleep or
presence sensor drops out for a moment, the hand start stays put until there is a reading
again; the first readable round applies the ordinary rule again. If the holiday
calendar drops out, the hand start stays put too until there is a reading again; the
calendar counts only when *Word that marks a holiday* is filled in. The decision names the zone in
the `hand_starts` attribute.

### Schedules

Once you have saved a resident, you set their schedules:

| Setting | What it does |
|---|---|
| **This is a holiday window** | applies only during the holiday schedule, replacing the ordinary windows then |
| **From** | the start of the window; may cross midnight |
| **Until** | the end of the window |
| **Days** | empty = every day |

A resident without a schedule does not take part in the schedule gate. Somebody
with no window on a day does not hold the house back that day.

### Sleep sensor: no sensor, but a button?

A button (`button` or `input_button`) cannot say whether you are asleep — its
state is the moment of the last press. What does work is an `input_boolean` you
toggle with a button: create the toggle, pick it as the sleep sensor with `on`
as the sleeping state, and let a button switch it. Anyone who does have a sleep
sensor (a bed sensor, a wireless charger) uses that: it is more accurate.

Leave the sleep sensor empty and that resident never counts as asleep.

## Step 11 — Doors and windows

An opening standing open long enough suspends the zones it affects.

| Setting | What it does |
|---|---|
| **Name** | a label to tell openings apart |
| **Sensor** | the door, window or skylight contact; a `binary_sensor.*`, `cover.*` or `sensor.*` |
| **State that means open** | usually `on` for a window contact, `open` for a skylight or shutter; `on` by default |
| **Zones affected** | empty = the whole installation |
| **Delay before suspending (seconds)** | empty or 0 = the moment it opens |

Pick `open` as the open state and `opening` and `closing` count as open too: a
shutter on its way is not shut.

**A shared appliance follows demand, not silence.** When the same boiler sits
as a source under several zones, it does not stop the moment one of those zones
is suspended: if another zone is asking for heat right then, that demand wins
and the boiler keeps running. A closed system simply has no way to heat one room
and not the other.

For that there is a second field on the openings list screen:

| Field | Meaning |
| --- | --- |
| **Appliances that stop for any opening** | empty = everything stays governed per zone |

Whatever you tick there stops the moment any opening in the installation stands
open, wherever it is and with its own delay — while everything else carries on
being governed per zone. Meant precisely for the boiler: linking that opening to
**every** zone stops the air conditioners in those rooms too, all year round,
while those belong under per-room control. Leave it empty and nothing about how
your installation behaves today changes.

The room then names `opening_open_elsewhere` as its reason, so you can see why
nothing is happening. Two things stay as they always were: a zone under override
and a hand-operated source are not steered, by this list either.

Every opening has its own id, stored invisibly, and that is what the bypass
switch hangs on. That id keeps existing when you replace the sensor; the
**Name** is just the label you see yourself. When an opening had no id yet,
that id is the sensor and the switch is named after the name that sensor
itself shows — should it appear later or be renamed, the switch name follows
it without a reload.

The switch is called `switch.*_<opening>_bypass`. On = the director pretends
this opening is not there: its own zones and the house-wide stop both ignore
it. There is no timer, it stays on until you turn it off yourself. While it
stands on with the opening really open, the director reports it under
*Repairs*.

## Step 12 — Save and close

Pick **✅ Save and close** in the main menu. Only then is the installation
written out.

If something is structurally wrong — a zone with no usable source, two sources
on the same entity, an outdoor window that admits nothing — you end up on the
**Something looks off** screen. There the field **What now** offers two choices.
*Keep these changes and go back* writes the installation out anyway and returns
to the main menu; *← Discard and go back* drops your change and takes you back to
adjust it.

It is a **warning, not a refusal**: an installation may deliberately be unusual,
and only you know whether it is. The same list also appears under **Repairs** for
as long as it applies.

## What you get in Home Assistant

One device per installation, holding:

| Entity | What for |
|---|---|
| `sensor.*_last_decision` | how many zones are being served, with the full plan as attributes |
| `sensor.*_would_command_<entity>` | the mode the director would put this appliance in — one sensor per appliance |
| `sensor.*_mismatch` | how many appliances currently sit somewhere other than where the plan wants them; 0 = director and house agree |
| `sensor.*_cheapest_heat_source` | which source delivers a kWh of heat cheapest right now (gas or electricity), with both costs as attributes; only there when gas price, power price and COP curve are set. Watching only: nothing is steered on it |
| `sensor.*_gas_and_air_conditioner_changeover_temperature` | the outdoor temperature below which gas is cheaper than the air conditioner at today's prices (the `verdict` attribute says: changeover, electric everywhere or gas everywhere); only there when gas price, power price and COP curve are set. Watching only |
| `sensor.*_gas_heating_hours` | a counter of the hours gas was heating (gas: the boiler; electric: an air conditioner); only present when gas price, power price and COP curve are set; it only rises, so Home Assistant keeps it as an hourly statistic, to use next to the gas meter and the air conditioner power to work out the COP curve. Watching only |
| `sensor.*_electric_heating_hours` | a counter of the hours electric was heating (gas: the boiler; electric: an air conditioner); only present when gas price, power price and COP curve are set; it only rises, so Home Assistant keeps it as an hourly statistic, to use next to the gas meter and the air conditioner power to work out the COP curve. Watching only |
| `sensor.*_<zone>_source` | which source serves this zone, with what the zone wanted, got and why |
| `binary_sensor.*_<zone>_blocked` | on when a zone got less than it asked for, or wanted to run but a circumstance held it back; the shut gates are in the attributes |
| `binary_sensor.*_<zone>_on_stand_in` | on when a zone runs on a stand-in appliance because its first choice is unreachable |
| `binary_sensor.*_stuck` | on when a zone sits on the same waiting reason too long |
| `switch.*_director` | the master switch; off = nothing is regulated |
| `switch.*_holiday_schedule` | makes every day count as a Saturday, or as its own holiday schedule |
| `switch.*_guest_mode` | keeps regulating while the residents are away |
| `switch.*_<zone>_override` | hands one zone over to you completely |
| `sensor.*_<zone>_override_ends` | when this zone's override ends; a timer card counts down to it |
| `switch.*_<opening>_bypass` | on = this opening counts nowhere; not for its own zones, nor for the house-wide stop |
| `number.*_<zone>_priority` | this zone's precedence; settable from an automation too |
| `number.*_pre_conditioning_duration` | how long one press of a pre-conditioning button lasts |
| `number.*_wanted_heating` | the temperature this zone heats to; its switch-on point and setpoint follow |
| `number.*_wanted_cooling` | the temperature this zone cools to; its switch-on point and setpoint follow |
| `number.*_heating_dead_band` | how far the room may drop before heating starts again (under *Configuration*) |
| `number.*_cooling_dead_band` | how far the room may rise before cooling starts again (under *Configuration*) |
| `number.*_heating_shift` | degrees added to the wanted heating temperature of every zone at once; +2 for visitors |
| `number.*_cooling_shift` | degrees added to the wanted cooling temperature of every zone at once |
| `number.*_reset_after_hours` | after this many hours everything asked for here falls back on the menu; 0 = never |
| `switch.*_reset_when_sleeping` | lets everything asked for here lapse the moment the house goes to sleep |
| `switch.*_reset_when_away` | lets everything asked for here lapse the moment everybody has left |
| `button.*_reset_now` | puts every wanted temperature back on what the menu says, at once |
| `button.*_<zone>_pre_condition` | pre-conditions this zone |
| `button.*_start_<zone>_by_hand` | starts this zone by hand through the waiting for a sleeper, the rise brake or the quiet window |
| `select.*_season` | sets the season by hand to Automatic, Summer or Winter; the choice survives a restart |

The zone entities sit under the zone's device (for example *Attic*), the house-wide ones under the
installation's device. Above are the id patterns; the entity id follows the name, so a zone's name comes first
(for example `number.attic_wanted_cooling`). Existing installations keep their old entity ids.

The names of these entities are translated, and Home Assistant derives the
entity id from the name. With Home Assistant in another language they are
called something else there; look for the name as it appears in the interface.

There is also a downloadable diagnostics export with the configuration, the
last snapshot read and the last plan.

The director decides again on **every state change** that matters to it — a
temperature, a window, presence, an override — and additionally on the **clock**:
a fixed re-evaluation as a safety net, plus exactly at the moments it expects in
the future itself (the end of a delay, a rest time or a request). That way a zone
where nothing changes is left alone, and it still steps in the moment a time
limit expires.

## The switches and buttons

- **Master switch** (`switch.*_director`): off = the director does nothing at
  all. It lets go of everything and sends nothing — not even an off command.
  Whatever is running at that moment simply keeps running; if you want it all
  off, switch it off yourself.
- **Guest mode** (`switch.*_guest_mode`): somebody untracked is staying, so
  "house empty" says nothing. Inside the guest window guest mode lifts the
  quiet window too. Sleep of those who are home still applies, and
  outside the guest window the ordinary gates take over.
- **Holiday schedule** (`switch.*_holiday_schedule`): every day counts as a
  Saturday, or as its own holiday window. It also switches on by itself once a
  configured calendar has a running event carrying the keyword. Without a
  keyword the calendars are ignored.
- **Override** (`switch.*_<zone>_override`): hands one zone over to you
  completely. The director sends that zone nothing at all — an off included.
  The circuit rules do still apply to the other rooms. It holds until you turn
  it off yourself, through the night and through an empty house as well: it is a
  decision you undo, not tonight's decision. That is what makes it usable to
  leave a zone to automations of your own for days. Switching an appliance off
  at the appliance *itself* does lapse at bedtime or on an empty house; that is
  below.
- **Opening bypass** (`switch.*_<opening>_bypass`): on = this opening does not
  exist for the director. It holds until you turn it off yourself; while it
  stands on with the opening really open, the director reports that under
  *Repairs*.
- **Pre-conditioning button** (`button.*_<zone>_pre_condition`) and **duration**
  (`number.*_pre_conditioning_duration`): see below.
- **Start by hand** (`button.*_start_<zone>_by_hand`): starts this zone yourself
  while the house still waits; see *Starting by hand* in Step 10.

## Actions

| Action | What for |
|---|---|
| `climate_director.evaluate` | decide again right now, without waiting for a state change |
| `climate_director.precondition` | start pre-conditioning |
| `climate_director.cancel_precondition` | call a running pre-conditioning request off |
| `climate_director.set_override` | hand one zone over for a duration, set its appliance, and carry out the choice on expiry (`turn_off` / `leave`) |
| `climate_director.clear_override` | end a zone's override the way the switch does: silently |

`climate_director.evaluate` is handy while setting up. In shadow mode it still
executes nothing — it only recomputes.

## Setting the wanted temperature

The settings of a zone hold three numbers per duty: the setpoint, the switch-on point and the dead band. Changing them
one by one in the menu is a lot of work when visitors arrive, so the director also offers them as entities you can put
on a dashboard. What you set in the menu stays the default; what you ask for here is on top of it.

- **Per zone and duty**: `number.*_wanted_heating` and `number.*_wanted_cooling`
  are the temperature the zone heats or cools to. The switch-on point and the setpoint follow, so the numbers stay in
  step. `number.*_heating_dead_band` and `number.*_cooling_dead_band` say how far the room may drift
  before the duty starts again.
- **For the whole house**: `number.*_heating_shift` and `number.*_cooling_shift` add degrees
  to every zone at once, on top of the wanted temperature of that zone.
- **Per zone**: every zone also has its own `Heating shift` and `Cooling shift`, added on top. Together with
  the house-wide one it is at most ±5 °C: house +5 and zone +5 gives +5, not +10.
- **Heating and cooling stay apart**: ask for heating higher than where cooling starts and the director caps it just
  below the cooling point, with at least half a degree in between. The entity then shows `capped_to_celsius` as an
  attribute and the log carries a warning. A zone whose values are unusable falls back on the menu.
- **Falling back**: `number.*_reset_after_hours` counts from the last change, and 0 means
  never. `switch.*_reset_when_sleeping` and
  `switch.*_reset_when_away` are optional, and `button.*_reset_now`
  does it by hand. Without any of these the values stay until you change them yourself; they also survive a restart.

A dashboard example is in [`docs/gewenste-temperatuur.md`](../gewenste-temperatuur.md).

## Pre-conditioning

The only way to run an empty house, and deliberately the only one you have to
switch on by hand.

- **With a button**: every zone has `button.*_<zone>_pre_condition`. How long
  such a press lasts sits in `number.*_pre_conditioning_duration` (60 minutes by
  default, a quarter of an hour to two hours).
- **With the action**:

  ```yaml
  action: climate_director.precondition
  data:
    zone_ids: [<zone>]
    minutes: 45
  ```

**Important:** you do not say what should happen. The request only opens the
door; after that the integration decides exactly as it would otherwise — the
dead band checks whether it is too cold or too warm, the season and the outdoor
window per source pick the appliance. If the room already sits right, the
appliance stays off.

During a pre-conditioning request the master switch, an override, the dead
band, the season, the outdoor window per source, windows and doors, the circuit
and the exclusive groups all keep applying. Skipped are: *somebody home*,
*awake*, *schedule*, *presence in the room*, the outdoor window per zone and the
quiet window.

An open window or door **refuses** a request. Whoever opened the window may
say: do it anyway.

```yaml
action: climate_director.precondition
data:
  zone_ids: [<zone>]
  minutes: 90
  ignore_openings: true
```

One limit you cannot forget: **it expires by itself.** Ask for longer than the
configured maximum and your request is shortened. Naming no time gives you the
maximum; zero or less is refused, since that is not a request but a typo.

A request always outranks the automation, whatever the hour. Only an open door
asks for confirmation: without *Do it anyway* the door refuses the request.

Call it off with `climate_director.cancel_precondition`.

## An override with a duration

The override switch above hands a zone back to you until you switch it off
yourself. If you want to set a zone yourself for an hour — "bedroom air
conditioner, one hour at 18 °C" — that is one action, not a script with a timer
beside it:

```yaml
action: climate_director.set_override
data:
  zone_id: bedroom
  hvac_mode: cool
  temperature: 18
  minutes: 60
  when_done: turn_off
```

The action does three things in the same decision round: it hands the zone over
to you (the override switch turns on), sets the appliance to the requested
**Mode** and **Temperature**, and remembers the **Duration**. Because handover
and mode go together, the director cannot switch your request off again in
between. The duration survives a restart.

| Field | Meaning |
|---|---|
| **Zone** (`zone_id`) | the zone's id, as in the settings |
| **Mode** (`hvac_mode`) | `heat`, `cool`, `fan_only` or `off`; the zone picks its highest-precedence source that can deliver that mode |
| **Temperature** (`temperature`) | the setpoint, in the unit of your Home Assistant; leave it out for the mode alone |
| **Duration** (`minutes`) | how long; leave it out and the override never lapses by itself, just like the switch |
| **On expiry** (`when_done`) | `turn_off` (default): the appliance goes off; `leave`: it stays as it stands |

On expiry the director sends exactly one command according to *On expiry* and
then simply decides about the zone again. If you switch the override switch off
by hand in the meantime, or call `climate_director.clear_override`, the
duration lapses silently: no command goes to the appliance, the director takes
the zone back and only switches the appliance off when its own decision needs
that. A source with *Start this appliance automatically* off therefore keeps
running until it stands in the way.

This replaces a dashboard button with a timer script: one button, one call to
`set_override`. Two things to know: if the zone has no source that can deliver
the requested mode, the call fails with an error that names the zone and the
mode; and in shadow mode the switch turns over but the appliance does not —
nothing is executed there, this included.

And a **Temperature** the appliance cannot handle is moved to the nearest
bound: the director refuses nothing, it asks for what the appliance does
accept.

## Watching a timed override on the dashboard

**What you need.** The examples below use the custom card **Simple Timer Card**
(<https://github.com/eyalgal/simple-timer-card>), which sits in the Marketplace:
Settings → Marketplace → search for "Simple Timer Card" → Install → then refresh
the page (older than 2026.11: HACS → Frontend → search → Download). Manually
works too: put `simple-timer-card.js` from the newest release
in `config/www` and add `/local/simple-timer-card.js` as a dashboard resource of
type `module`. The integration works without this card as well — the end-time
sensor is there either way; the card is only for the dashboard.

`sensor.*_<zone>_override_ends` carries the moment at which a zone's override
ends. That is all a timer card needs: with `mode: timestamp` the card reads the
state as the end time, and `unknown` means there is nothing to count down — no
override, an override without a duration, or one that has just lapsed. The
`start_time` attribute carries the moment the override was set; that is the
default of `start_time_attr`, and the card uses it for its progress ring.

This is that dashboard: first a button that starts the override, below it the card
with the cancel button. One button, one action — this is the button that replaces
the old timer scripts, and you make one per duration you want:

```yaml
type: vertical-stack
cards:
  - type: button
    name: Bedroom cool for 1 hour
    icon: mdi:snowflake
    tap_action:
      action: perform-action
      perform_action: climate_director.set_override
      data:
        zone_id: slaapkamer
        hvac_mode: cool
        temperature: 21
        minutes: 60
        when_done: turn_off
  - type: custom:simple-timer-card
    entities:
      - entity: sensor.<device>_slaapkamer_override_ends
        mode: timestamp
        name: Bedroom
        icon: mdi:timer
        buttons:
          - action:
              action: perform-action
              perform_action: climate_director.clear_override
            icon: mdi:close
            name: Cancel
            show_when: [running, finished]
    show_timer_presets: false
    show_active_header: false
    expire_action: remove
    visibility:
      - condition: state
        entity: sensor.<device>_slaapkamer_override_ends
        state_not: unknown
      - condition: state
        entity: sensor.<device>_slaapkamer_override_ends
        state_not: unavailable
```

The card's presets (`timer_presets`) do not work here: the card cannot start a
timestamp sensor itself — that stands in the card's configuration documentation —
and that is why the start button sits beside it as a separate card.

The button carries no `data`: `simple-timer-card` sends the sensor itself as the
target, and `climate_director.clear_override` accepts that. That is the second
way to name a zone: next to **Zone** (`zone_id`) both actions also accept
**Entity** (`entity_id`) — the override switch (`switch.*_<zone>_override`) or
the end-time sensor of a zone. An automation can therefore point straight at
what it already has, without naming the zone. Only an override entity of this
integration counts; any other entity is refused with a message.

An override that was already running before you installed this version has no
start time in the state file: the sensor still shows its end time, and only the
progress ring stays at the beginning until the override lapses.

## Taking charge yourself

- **Switching an appliance off yourself** (at the appliance or on the remote)
  silences that zone. The director does not put it back on two seconds later.
  The zone takes part again once you switch it back on, once somebody comes
  home to an empty house, once everybody who is home turns in, or once it is
  the next day (past midnight).
- **Switching an appliance on by hand for a few hours** is done with
  `climate_director.set_override` (see above): one call hands the zone over and
  sets the appliance, and after the duration the director tidies up itself. A
  script beside it that sets the appliance directly only works as long as you
  hand that zone back to yourself with the override for the duration; without
  the override the director works out its own plan at the next evaluation and
  switches your appliance off again. An appliance with *Start this appliance
  automatically* off needs no override.
- **A room you always operate yourself**: still make it a zone (otherwise the
  integration does not know that appliance exists), pick the appliance's own
  `climate.*` entity as the indoor sensor, and turn *Start this appliance
  automatically* off on the source.

## Judging a shadow run

Three sensors make a shadow run judgeable afterwards:

- **`sensor.*_mismatch`** is the headline number. Zero means the director agrees
  with whatever is running at that moment. A brief spike is normal; a reading
  that stays up is a real disagreement. Put this sensor in a history graph.
- **`sensor.*_would_command_<entity>`** goes next to the history of the
  `climate` entity it names. Two lines following each other = the director
  decided the same thing your automations did.
- **`sensor.*_<zone>_source`** and **`binary_sensor.*_<zone>_blocked`** then
  tell you *why*: which source was chosen, and which gate held a zone back.

## Blueprints and notifications

Climate Director sends no messages of its own. Where a notification goes, how
it sounds and whether it may arrive at night differs per household. Instead the
integration lays out events and sensors for your own automation to hang on.
Three of them you should not skip:

| Blueprint | Why you cannot do without it | Import link |
|---|---|---|
| **Monitoring** | reports silent failure: a zone that is stuck, or a zone running on a dearer stand-in appliance | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/monitoring.yaml` |
| **Refused pre-conditioning** | you pressed a button and nothing happened; this reports it, with a *Do it anyway* button | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/precondition_refused.yaml` |
| **What was decided** | the handiest tool while configuring and during a shadow run | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/decisions.yaml` |

Import them through **Settings → Automations and scenes → Blueprints → Import
blueprint**, with the link above.

> **Importing alone is not enough.** A blueprint is a template; nothing listens
> until you build an automation from it. Do that right after importing.

For as long as nobody is listening for a refused pre-conditioning request, Home
Assistant carries a repair notice about it. That disappears by itself once an
automation stands on that event.

The **What was decided** notice speaks plain language by default: the
integration builds the sentence itself, in the language of your interface, with
the room, what happens, the appliance by the name you gave it and the reason as
an ordinary sentence — for instance *Living room: is going to heat with Boiler
at 23.0 °C — the room is asking for it.* The *Bericht / Message* field stays a
template: leave it alone and you get that sentence, and write your own text and
it is kept as it is. The reason itself stays a stable value to filter on either
way. The
`climate_director_decision` event carries those four fields ready-made —
`reason_text`, `action_text`, `source_name` and `message` — so an automation
can build a readable message without templates; `reason` stays the filter word
and `reason_text` is that same reason as an ordinary sentence.

To hear only when something really changes, fill in *Alleen deze acties / Only
these actions* in the blueprint. The event carries the fixed field `action` for
that, with one of five values: `heat` (*is going to heat*), `cool` (*is going to
cool*), `off` (*is going off*), `stays_off` (*stays off*) or `left_alone` (*is
left alone*). Pick only `off` and you get a notice whenever an appliance goes
off, with the reason, and not every time a room stays off. Leave that field empty
and you get every action.

## Troubleshooting

- **`binary_sensor.*_stuck`** comes on when a zone sits on the same waiting
  reason too long (15 minutes by default) — and only for that. A full outdoor
  unit does not count: it only frees up once another room stops asking, and that
  may take hours. That room is still recorded as blocked. The
  `unusable_entities` attribute additionally lists which configured entities
  cannot be read — mistyped, deleted, or temporarily `unavailable`, and a sensor
  that reads fine but yields no number as well (`no number`). That does not
  raise the sensor; a repair notice follows for it after five minutes.
- **`binary_sensor.*_<zone>_on_stand_in`** comes on when a zone runs on a source
  that was not the first choice, because the first choice is unreachable. The
  room simply gets warm — and that is exactly why, without a sensor, you notice
  nothing until the energy bill arrives.
- **Repair notices** under *Repairs* show structural mistakes in the
  configuration. The zones that are sound carry on being regulated; one broken
  zone does not stop the installation.
- **An entity that cannot be read for five minutes** is listed there too, along
  with which ones. That is a mistake in reality rather than in the
  configuration: a sensor with a flat battery, an appliance off the network, or
  an entity that was renamed. The settling time keeps a brief hiccup during a
  restart out of it. It counts especially for an unreadable indoor temperature,
  since the director then leaves a running appliance alone and that appliance
  holds its outdoor unit to its duty.
- **A role asking for a mode the appliance cannot run** appears there too, after
  five minutes. Think of a source with the *heating and cooling* role on a unit
  reporting only `heat` and `off`: the director skips it for cooling, and from
  the outside that looks like a room with nothing to do. Check the role under
  *Configure*, or the appliance's `hvac_modes` under *Developer tools*.
- **An appliance that does not carry out its command** reports itself after
  about ten minutes. The director has been asking the same thing all that time
  and the appliance keeps reporting something else: the call is accepted and
  nothing happens, or the appliance puts itself straight back. Check whether the
  appliance is reachable, whether it accepts the mode, and whether something
  else is putting it back — a thermostat schedule or another automation. In
  shadow mode this notice never appears: nothing is executed there on purpose.
- **A saved state that had to be set aside** reports itself under *Repairs*
  too. The storage file holds the running pre-conditioning requests and the appliances
  you switched off by hand. When it turns out unreadable it is renamed and the
  director starts with an empty state: those requests and switch-offs are gone,
  the rest of your installation is not. To get them back, restore the file from
  a backup and reload the integration.
- **Sleep settings without a sleep sensor** — a sleep window, sleeping in or a deadline without a sleep sensor
  can never work; the notice names the dead settings. Add a sleep sensor or remove those settings.
- **A window that never opens** — start and end coincide; the notice names the window. Choose a different start
  or end time.
- **A half-filled guest window** — only one end is filled in, so guest mode applies all day. Fill in both ends
  or leave the window empty.
- **A cover with the wrong open state** — a cover reports `open`; with any other state it never counts as open.
  Set the opening state to `open`.
- **A stuck time below the configured rest** — the stuck notice fires while a circuit or source takes its rest.
  Raise the stuck time above the rest or lower the rest.
- **The schedule gate without a schedule on a weekday** — nothing can start that day; the notice names the
  weekdays. Add an ordinary schedule or turn the schedule gate off.
- **A source that is not started automatically, in a boiler's area** — if *Start this appliance automatically* is off
  and the source falls under a boiler's *Zones this appliance also serves* without the two standing in one exclusive
  group, nothing holds the source back while the boiler runs; the notice names the source and the boiler. Put them
  in one exclusive group.
- **A boiler under more than one zone without an area** — a source with *Heating only* that stands under two or more
  zones while *Zones this appliance also serves* is filled in nowhere: without an area nothing keeps another appliance
  from running beside the boiler. The notice names the appliance. Fill in the zones the boiler also serves.
- **The diagnostics** (downloadable at the integration) hold the configuration,
  the last snapshot read and the last plan. With those three, any decision is
  exactly reproducible.

Under **Repairs** you may run into these notices, with what they mean and what to do:

- **Climate Director: <count> opening(s) of <name> are bypassed while open**
  — you bypassed an opening while it really stands open; close the opening or
  switch the bypass off.
- **Climate Director: <count> appliance(s) of <name> do not carry out their command**
  — an appliance accepts the call but does not change; check that it is
  reachable and that nothing else puts it back.
- **Climate Director: <name> had to set its saved state aside** — the state
  file was unreadable and has been renamed; requests and hand-backs from before
  the restart are gone, so restore the file from a backup if you need them.
- **Climate Director: <name> has a configuration problem** — the installation
  is structurally wrong; the zones that are fine are still regulated, so check
  the configuration.
- **Climate Director: <name> has hand-operated duties** — a zone only has
  sources that never start by themselves; switch *Start this appliance automatically* on or
  confirm the notice.
- **Nobody hears a refused pre-conditioning request** — no automation listens
  for the refusal event; import the *Refused pre-conditioning* blueprint
  (`precondition_refused.yaml`) and build an automation from it.
- **Climate Director: <name> sets a season that locks <count> duty/duties out**
  — the season is set to one in which an installed duty can never run; change
  the season or the duty.
- **Climate Director: <name> cannot read <count> entity(ies)** — a configured
  entity does not exist, is gone or produces no number; correct the entity or
  bring the sensor back.
- **Climate Director: <name> asks for a mode that <count> appliance(s) cannot run**
  — a role asks for a mode the appliance does not report; change the role or
  pick another appliance.

## Known limitations

- Shadow mode exists to let the director watch along on your installation
  for a few weeks first, before it may switch anything. Judge every round by
  the shadow run: what is proven in one house is not yet proven in yours.
- An appliance **without a circuit** can have its own rest time: the field
  **Rest before this appliance may restart (seconds)** (`min_cycle_time` per
  source). It is not filled in automatically: set it by hand on every source
  without a circuit.
- One indoor sensor per zone: the whole zone follows that single reading.
- Dry (dehumidifying) is not a task of its own for the director.
- Precipitation counts as yes/no: there is no threshold.

## Use cases

The integration knows three shapes:

1. **Gas per zone.** Every zone has its own boiler or gas heater as source.
2. **One multi-split.** Several zones hang on the same air-conditioning
   circuit, with a priority per zone.
3. **The combination.** Air-conditioning circuits for the rooms, one shared
   heat source (a boiler, say) for the rest.

## Interface glossary

The screens and buttons use the words below. They stand together here
because the text above does not name all of them literally.

| Word | Screen |
|---|---|
| Delete this circuit | Air conditioning circuit |
| Circuit | Air conditioning circuits |
| Delete this group | Exclusive group |
| Delete this heat source | Shared heat source |
| Heat source | Shared heat sources |
| Delete this opening | Opening |
| Delete this window | Quiet window |
| Delete this resident | Resident |
| Delete this source | Source |
| Delete this schedule | Schedule |
| Delete this zone | Zone |

## Languages

The explanation under every input follows your Home Assistant's language.
Shipped: Dutch, English, German, French, Spanish and Arabic.

[![Buy me a coffee on Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)
