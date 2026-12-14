# Climate Director — Installatiehandleiding (Nederlands)

[![Koop me een koffie op Ko-fi](https://img.shields.io/badge/Ko--fi-Koop%20me%20een%20koffie-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)

Deze handleiding legt stap voor stap uit hoe je Climate Director installeert en
instelt. Volg de stappen gewoon van boven naar beneden; elke stap bouwt voort op
de vorige.

## Inhoud

- [Wat is Climate Director](#wat-is-climate-director)
- [Wat je nodig hebt](#wat-je-nodig-hebt)
- [Stap 1 — Installeren](#stap-1--installeren)
- [Stap 2 — De integratie toevoegen](#stap-2--de-integratie-toevoegen)
- [Het hoofdmenu](#het-hoofdmenu)
- [Stap 3 — Algemene instellingen](#stap-3--algemene-instellingen)
- [Stap 4 — Zones](#stap-4--zones)
- [Stap 5 — Bronnen](#stap-5--bronnen)
- [Stap 6 — Airco-circuits](#stap-6--airco-circuits)
- [Stap 7 — Gedeelde warmtebronnen](#stap-7--gedeelde-warmtebronnen)
- [Stap 8 — Exclusieve groepen](#stap-8--exclusieve-groepen)
- [Stap 9 — Stiltevensters](#stap-9--stiltevensters)
- [Stap 10 — Bewoners](#stap-10--bewoners)
- [Stap 11 — Deuren en ramen](#stap-11--deuren-en-ramen)
- [Stap 12 — Opslaan en sluiten](#stap-12--opslaan-en-sluiten)
- [Wat je in Home Assistant krijgt](#wat-je-in-home-assistant-krijgt)
- [De schakelaars en knoppen](#de-schakelaars-en-knoppen)
- [Acties](#acties)
- [De gewenste temperatuur instellen](#de-gewenste-temperatuur-instellen)
- [Vooruit verwarmen en koelen](#vooruit-verwarmen-en-koelen)
- [Een override met een looptijd](#een-override-met-een-looptijd)
- [Een override met looptijd op het dashboard](#een-override-met-looptijd-op-het-dashboard)
- [Zelf de baas](#zelf-de-baas)
- [Een schaduwrun beoordelen](#een-schaduwrun-beoordelen)
- [Blueprints en meldingen](#blueprints-en-meldingen)
- [Problemen oplossen](#problemen-oplossen)
- [Bekende beperkingen](#bekende-beperkingen)
- [Gebruiksscenario's](#gebruiksscenarios)
- [Woordenlijst van de interface](#woordenlijst-van-de-interface)
- [Talen](#talen)
## Wat is Climate Director

Climate Director is een integratie voor Home Assistant die bestaande
klimaatapparaten aanstuurt. Hij bezit zelf geen hardware: hij dirigeert de
`climate`-entiteiten die je al hebt — een cv-ketel, een warmtepomp, airco's.
Op elk moment berekent hij één samenhangende eindtoestand voor het hele huis
en zet die om in service calls.

**Schaduwmodus staat standaard aan.** De integratie berekent dan elke
beslissing en laat zien wat ze gedaan zou hebben, maar stuurt niets aan. Zo kun
je hem wekenlang naast je bestaande automatiseringen laten meedraaien en pas
overstappen als je er vertrouwen in hebt.

Drie begrippen vormen de basis:

| Begrip | Betekenis |
|---|---|
| **Zone** | Een ruimte. Beschrijft *wat je wilt*: gewenste temperatuur, wanneer verwarmen of koelen mag beginnen, en in welk seizoen. |
| **Bron** | Een apparaat dat een zone kan bedienen, met een taak (verwarmen, koelen of beide), een voorkeursvolgorde en een buitentemperatuurvenster. |
| **Airco-circuit** | Eén buitenunit met de binnenunits die eraan hangen. Beschrijft *wat technisch tegelijk kan*. |

De vuistregel voor een gedeelde buitenunit: alle binnenunits op één circuit
doen dezelfde taak — verwarmen, koelen, uit, of alleen ventileren. Twee
binnenunits op één buitenunit kunnen dus niet tegelijk de ene verwarmen en de
andere koelen. Climate Director weet welke units bij elkaar horen en lost dat
conflict voor je op.

## Wat je nodig hebt

| Entiteit | Verplicht | Waarvoor |
|---|---|---|
| Eén `climate.*` per zone | **ja** | zonder apparaat valt er niets aan te sturen |
| Eén temperatuursensor per zone | **ja** | zonder meting weet de integratie niet of het te koud of te warm is; een `climate.*` met `current_temperature` mag ook |
| `sensor.*` of `weather.*` buitentemperatuur | nee | alleen nodig als je grenzen op buitentemperatuur wilt — gas onder 3 °C, warmtepomp erboven, bijvoorbeeld |
| `weather.*` of `sensor.*` neerslag | nee | alleen als neerslag de 'zet een raam open'-grens mag opheffen |
| `person.*` of `device_tracker.*` per bewoner | ja, zodra je bewoners instelt | anders kan die bewoner nooit thuis zijn |
| Een slaapsensor per bewoner | nee | zonder deze telt niemand ooit als slapend |
| `binary_sensor.*` aanwezigheid per zone | alleen als een zone op *de ruimte zelf* draait | dan is het de enige poort die de zone heeft |
| `binary_sensor.*`, `cover.*` of `sensor.*` deur, raam of dakraam | nee | schort de gekoppelde zones op zolang het openstaat |
| `calendar.*` | nee | zet het vakantieschema vanzelf aan; werkt alleen met een trefwoord |
| Een seizoensentiteit | nee | alleen als je het seizoen niet uit de maand wilt afleiden |

Helpers hoef je nergens voor aan te maken. Alle schakelaars en regelaars maakt
de integratie zelf.

**Eenheden:** de integratie volgt het eenhedenstelsel van Home Assistant. Je
hoeft niets om te rekenen: metingen en setpoints verschijnen in de eenheid die
je in Home Assistant hebt ingesteld.

Een entiteit die haar eigen eenheid noemt wordt in díe eenheid gelezen — een
sensor via `unit_of_measurement`, een weersbron via `temperature_unit`. Dat is
precies wat je nodig hebt bij een sensor zonder `device_class: temperature`:
die rekent Home Assistant zelf niet om.

## Stap 1 — Installeren

**Minimale versie:** Home Assistant **2025.3** of nieuwer. De integratie voegt
haar entiteiten toe met `AddConfigEntryEntitiesCallback`, en die API bestaat sinds
2025.3.

**Via de Marketplace** (Home Assistant 2026.11 of nieuwer, aanbevolen):

1. Ga naar **Instellingen → Marketplace**.
2. Kies rechtsboven **Add from link**.
3. Vul `Sarnog/ha-climate-director` in en kies **Add**. De Marketplace vraagt de
   eerste keer om GitHub te koppelen; dat is nodig voor eigen repositories.
   Vraagt hij om het type, kies dan **Integration**.
4. Open de repository, installeer **Climate Director** en herstart Home Assistant.

**Via HACS** (Home Assistant ouder dan 2026.11):

1. Open HACS.
2. Ga naar de drie puntjes rechtsboven en kies **Aangepaste repositories**.
3. Voeg deze URL toe, met categorie **Integratie**:

   ```
   https://github.com/Sarnog/ha-climate-director
   ```

4. Zoek in HACS op **Climate Director**, installeer, en herstart Home Assistant.

**Handmatig:**

1. Download of kloon deze repository.
2. Kopieer de map `custom_components/climate_director` naar de map
   `custom_components` in je Home Assistant-configuratie.
3. Herstart Home Assistant.

## Stap 2 — De integratie toevoegen

1. Ga naar **Instellingen → Apparaten en diensten → Integratie toevoegen**.
2. Zoek **Climate Director** en kies hem.
3. Geef de installatie een **naam**. Die naam wordt de titel en komt vóór de
   naam van elke entiteit die de integratie maakt.
4. Laat **Schaduwmodus** aan staan. Zo kijk je eerst mee voordat er echt iets
   aangestuurd wordt.
5. Sla op. De installatie verschijnt op het tabblad **Integraties**.

Alles daarna bouw je op via **Configureren** bij deze integratie.

## Het hoofdmenu

Onder **Configureren** vind je het hoofdmenu, in deze volgorde:

| Menu | Waarvoor |
|---|---|
| **Algemene instellingen** | buitentemperatuur, seizoen, poorten, vensters, agenda's, schaduwmodus |
| **Zones en bronnen** | per ruimte: temperatuur, aan- en uitpunten, en de apparaten die erbij horen |
| **Airco-circuits** | welke binnenunits één buitenunit delen |
| **Gedeelde warmtebronnen** | een ketel of warmtepomp waar meerdere kamers op draaien |
| **Exclusieve groepen** | apparaten die nooit tegelijk mogen draaien |
| **Stiltevensters** | uren waarin de director uit zichzelf niets begint |
| **Bewoners** | wie er thuis is, wie slaapt, en ieders rooster |
| **Deuren en ramen** | welke openingen welke zones stilzetten |
| **✅ Opslaan en sluiten** | pas hier wordt alles echt opgeslagen |

Twee dingen maken het menu prettig:

- Elk scherm eindigt met **Als je hier klaar bent**, met de keuze “Deze
  wijzigingen bewaren en teruggaan” of “Verwerpen en teruggaan”.
- Elke keuzelijst heeft een regel **← Terug naar het hoofdmenu**.

Je zit dus nergens vast. Teruggaan kan altijd, ook met een half ingevuld
scherm — wat je intikte gaat dan verloren. En er wordt **niets** opgeslagen tot
je in het hoofdmenu **Opslaan en sluiten** kiest.

## Stap 3 — Algemene instellingen

| Instelling | Wat het doet |
|---|---|
| **Buitentemperatuursensor** | voedt elke buitengrens. Zonder sensor telt elke ingestelde grens als niet gehaald en staat de installatie stil |
| **Dode band buitentemperatuur** | hoeveel graden een lopende taak voorbij zijn buitengrens mag doorlopen voordat hij omslaat; standaard 0,5, nul zet hem uit |
| **Verwarmingssysteem** | *Centraal* of *Per zone*, zie hieronder |
| **Herkomst seizoen** | waar het seizoen vandaan komt: de maand, een entiteit, of vast zomer/winter |
| **Seizoensentiteit** | alleen nodig als de bron op *entiteit* staat; ook de ingebouwde `season.*`-entiteit is kiesbaar. Staat de bron op *entiteit* zonder gekozen entiteit, dan weigert het scherm op te slaan: het seizoen blijft dan onbekend en elke taak met een seizoensbeperking doet niets |
| **Halfrond** | welke maanden als zomer tellen wanneer het seizoen uit de maand komt: noordelijk april–september, zuidelijk oktober–maart |
| **Iemand die thuis is moet wakker zijn** | aan = het huis wacht tot er iemand thuis én wakker is; uit = slapen telt niet |
| **Het rooster van een bewoner moet openstaan** | aan = het huis wacht op het eerste roostervenster; uit = alleen aanwezigheid telt |
| **Vakantieagenda's** | welke agenda's een vakantie mogen aankondigen; meerdere toegestaan |
| **Woord dat vakantie aangeeft** | het trefwoord dat een agenda-item moet dragen; leeg = agenda's worden genegeerd |
| **Maximale vooruitlooptijd (minuten)** | het plafond op één verzoek; standaard 120 minuten |
| **Gastenmodus vanaf** | het begin van het venster waarin de gastenmodus geldt; leeg = de hele dag |
| **Gastenmodus tot** | het einde van dat venster; leeg = de hele dag |
| **Dagen van de gastenmodus** | op welke weekdagen dat venster geldt; leeg = elke dag |
| **Zone geldt als vastgelopen na (minuten)** | na hoeveel minuten wachten een zone als vastgelopen geldt; 0 zet de melder uit |
| **Neerslagbron** | een `weather.*`- of `sensor.*`-entiteit die zegt of er neerslag valt; leeg = de neerslagregel doet niet mee |
| **Toestanden die als neerslag tellen** | welke standen van die entiteit neerslag betekenen; standaard regen, sneeuw en hagel |
| **Hoe lang neerslag blijft tellen (minuten)** | nalooptijd na het stoppen van de neerslag; standaard 15 minuten |
| **Schaduwmodus** | aan = alles doorrekenen, niets aansturen |

### Energie en kosten

Vergelijk wat een kWh warmte kost uit gas en uit de airco's. Geef stroom en gas elk een vaste prijs of een sensor en
vul de COP-curve in om de vergelijking aan te zetten. Met Schakel op kosten kiest de goedkoopste bron ook echt welk
apparaat verwarmt; zonder kijkt de sensor *Goedkoopste warmtebron* alleen mee.

| Instelling | Wat het doet |
|---|---|
| **Entiteit stroomprijs** | de huidige prijs van een kWh stroom, bijvoorbeeld uit een dynamisch contract; heeft voorrang op de vaste prijs zolang de sensor een getal geeft |
| **Vaste stroomprijs (per kWh)** | vaste prijs per kWh stroom; geldt als er geen sensor is of de sensor niets geeft; 0 = niet ingesteld |
| **Entiteit terugleverprijs** | de prijs die je krijgt voor een teruggeleverde kWh; telt als stroomprijs bij zonne-overschot; met de vaste terugleverprijs leeg = altijd de stroomprijs |
| **Vaste terugleverprijs (per kWh)** | vaste vergoeding per teruggeleverde kWh; geldt als er geen sensor is of de sensor niets geeft; 0 = niet ingesteld |
| **Sensor zonne-overschot** | zonne-overschot in kW (boven 0,1 = overschot, en het blijft nog 15 minuten gelden); leeg = nooit een overschot |
| **Entiteit gasprijs** | de huidige prijs van een m³ gas, bijvoorbeeld uit een dynamisch contract; heeft voorrang op de vaste gasprijs zolang de sensor een getal geeft |
| **Vaste gasprijs (per m³)** | vaste prijs per m³ gas, alles inbegrepen; geldt als er geen sensor is of de sensor niets geeft; zonder beide wordt de sensor niet aangemaakt |
| **Calorische waarde van gas (kWh per m³)** | warmte per m³ gas; standaard 9,77 |
| **Rendement van de ketel (0 tot 1,2)** | hoeveel van die warmte de radiatoren bereikt; standaard 0,9 |
| **COP-curve van de airco's** | punten `buitentemperatuur:COP` met komma's gescheiden, bijvoorbeeld `-5:2.8, 7:3.8, 15:4.5`; leeg = de sensor wordt niet aangemaakt |
| **Schakel op kosten** | aan = de goedkoopste bron kiest of gas of de airco verwarmt, in elke zone met een gas- én een elektrische bron; uit = alleen kijken |
| **Seizoenslot** | aan = in de zomer kiest de director altijd de airco om te verwarmen, gas blijft terugval; uit = kosten en koudegrens beslissen het hele jaar |
| **Koudegrens** | onder deze buitentemperatuur verwarmt altijd gas; leeg = geen koudegrens; standaard 2 °C |
| **Marge voor omschakelen (%)** | hoeveel procent goedkoper de andere bron moet zijn voor het omschakelt; standaard 10 |

### Neerslag zet de buitengrens opzij

De buitengrens per zone is een zuinigheidsregel met een aanname eronder: is
het buiten aangenamer dan binnen, dan kun je beter een raam openzetten dan de
airco aanzetten. Valt er neerslag, dan blijft dat raam dicht en gebeurt er
dus niets, terwijl het binnen te warm of te koud blijft.

Stel daarom een **neerslagbron** in. Zolang die neerslag meldt, slaat Climate
Director de **buitengrens per zone** over — precies zoals een vooruit-verzoek
dat doet. De dode band, het seizoen en de buitengrens **per bron** blijven
gewoon gelden; die kiezen nog steeds het apparaat. De nalooptijd zorgt dat een
bui van vijf minuten de regeling niet laat stuiteren. Zonder bron doet de
neerslagregel niet mee.

Een ruimte zonder ramen heeft er niets aan. Zet daar in de zone **Neerslag
heft de 'zet een raam open'-regel niet op** aan, en de buitengrens blijft ook
bij neerslag gelden.

### Verwarmingssysteem: centraal of per zone

| Keuze | Wat het betekent | Zo vul je het in |
|---|---|---|
| **Centraal** | Eén warmtebron voor het hele huis. Aanzetten voor één kamer verwarmt de rest mee. Denk aan één slimme thermostaat, met of zonder radiatorknoppen. | Zet **dezelfde** thermostaat als bron onder elke zone |
| **Per zone** | Elk deel van het huis kan zijn warmte apart krijgen, via een zoneventiel of een eigen warmtebron. | Geef elke zone zijn **eigen** klep of apparaat als bron; is er één gedeelde ketel, zet die er dan bij als gedeelde warmtebron |

Slimme radiatorknoppen alleen zijn géén zonering: het huis heeft dan nog steeds
één circuit en één warmtebron die voor iedereen tegelijk aan of uit gaat. Kies
dan **Centraal**. Eén ketel met drie zoneventielen is juist **Per zone**.

Deze instelling verandert niets aan wie er mag draaien. Hij legt vast wat je
installatie is, zodat de configuratiecontrole kan waarschuwen als je invulling
er niet bij past.

## Stap 4 — Zones

Een zone is een ruimte. Per zone stel je in:

| Instelling | Wat het doet |
|---|---|
| **Naam** | de naam die overal terugkomt |
| **Binnentemperatuursensor** | waarop de dode band rekent; een `climate.*` die zelf meet mag ook |
| **Voorrang op een gedeelde buitenunit** | hoe hard deze zone een gedeelde buitenunit claimt; **lager wint**. Op één circuit mag geen nummer dubbel voorkomen |
| **Wat bepaalt of deze zone draait** | *het huishouden* (rooster, slaap, iemand thuis) of *de ruimte zelf* (alleen de aanwezigheidssensor) |
| **Aanwezigheidssensor van deze zone** | de sensor die zegt dat de kamer bezet is |
| **Toestand die bezet betekent** | de toestand die die sensor als bezet teruggeeft |
| **Nog zo lang als bezet tellen (seconden)** | de marge die knipperende melders opvangt |
| **Neerslag heft de 'zet een raam open'-regel niet op** | aan voor een ruimte zonder ramen; daar blijft de buitengrens ook bij neerslag gelden |
| **Volgt de kostenregeling** | uit = deze zone doet niets met de kosten en de buitenvensters van haar bronnen beslissen; standaard aan |
| **Eigen koudegrens** | onder deze buitentemperatuur verwarmt in deze zone altijd gas; leeg = de koudegrens van de energie-instellingen |
| **Deze zone mag verwarmen** | uit = deze kamer wordt nooit verwarmd |
| **Doeltemperatuur verwarmen** | het setpoint dat het apparaat krijgt als verwarmen draait — niet het startpunt |
| **Begin met verwarmen bij** | verwarmen start bij deze binnentemperatuur of lager |
| **Dode band verwarmen** | hoe ver boven het startpunt verwarmen stopt |
| **Alleen verwarmen onder deze buitentemperatuur** | daarboven blijft verwarmen uit; leeg = geen grens |
| **Deze zone mag koelen** | uit = deze kamer wordt nooit gekoeld |
| **Doeltemperatuur koelen** | het setpoint dat het apparaat krijgt als koelen draait |
| **Begin met koelen bij** | koelen start bij deze binnentemperatuur of hoger |
| **Dode band koelen** | hoe ver onder het startpunt koelen stopt |
| **Alleen koelen boven deze buitentemperatuur** | daaronder blijft koelen uit; leeg = geen grens |
| **Alleen koelen in de zomer** | koppelt koelen aan het seizoen uit de algemene instellingen |

### Zo werkt de dode band

Aan- en uitschakelen gebeuren op twee verschillende temperaturen, zodat een
apparaat niet op één tiende graad blijft klepperen:

- verwarmen start bij `binnen ≤ startpunt` en stopt bij `binnen ≥ startpunt + band`;
- koelen start bij `binnen ≥ startpunt` en stopt bij `binnen ≤ startpunt − band`.

Het startpunt telt als bereikt, het stoppunt als gepasseerd. Eén graad band is
een verstandig begin.

Stopt een taak omdat de kamer op temperatuur is, dan zegt de melding van **Wat er
besloten is** precies dat. Houdt een buitengrens een taak tegen, dan noemt de
melding die taak: *het is buiten te warm om te verwarmen* bij **Alleen verwarmen
onder deze buitentemperatuur**, en *het is buiten te koud om te koelen* bij
**Alleen koelen boven deze buitentemperatuur**.

### Wat het scherm weigert

Vier dingen worden bij het opslaan geweigerd, omdat ze een zone opleveren die
er wel staat maar nooit iets doet:

- een **lege naam** — de naam bepaalt het interne id van een nieuwe zone;
- een **streeftemperatuur aan de verkeerde kant van het startpunt** — het
  apparaat krijgt dan een temperatuur waar het niets voor hoeft te doen;
- **banden die elkaar raken of overlappen**: het stoppunt van verwarmen ligt op
  of boven het startpunt van koelen, of het stoppunt van koelen op of onder het
  startpunt van verwarmen — dan zou de kamer om de beurt verwarmen en koelen;
- de zone op **de ruimte zelf zonder aanwezigheidssensor**, of een zone die
  **niet mag verwarmen en niet mag koelen**.

### Huishouden of de ruimte zelf

- **Het huishouden** (standaard): rooster, slaap en iemand-thuis tellen mee.
  Stel je óók een aanwezigheidssensor in, dan geldt die als extra voorwaarde:
  het huishouden moet het toestaan **en** de kamer moet bezet zijn.
- **De ruimte zelf**: rooster, slaap en iemand-thuis worden overgeslagen.
  Alleen de aanwezigheidssensor beslist. Dit vereist dus een
  aanwezigheidssensor, anders kan de zone nooit draaien.

Zo kan de ene kamer op het rooster lopen en de andere op aanwezigheid.

## Stap 5 — Bronnen

Een bron is een apparaat dat de zone kan bedienen. Nadat je een zone hebt
opgeslagen, kies je meteen de bronnen ervan.

| Instelling | Wat het doet |
|---|---|
| **Naam** | een eigen naam voor deze bron; leeg = de kiezer noemt het apparaat zelf |
| **Climate-entiteit** | het apparaat zelf |
| **Wat dit apparaat kan** | alleen verwarmen, alleen koelen, of allebei. Een ketel is *alleen verwarmen* |
| **Energiebron van dit apparaat** | gas of elektrisch, voor de kostenvergelijking; leeg = het buitenvenster beslist, zoals altijd |
| **Dit apparaat automatisch aanzetten** | uit laat hem met rust, zie hieronder |
| **Volgorde binnen deze zone** | welke bron de voorkeur heeft; **lager wint** |
| **Gebruiken vanaf deze buitentemperatuur** | de ondergrens; hoort bij het venster |
| **Gebruiken tot deze buitentemperatuur** | de bovengrens; hoort niet bij het venster |
| **Zones die dit apparaat mee bedient** | de kamers die dit apparaat meeverwarmt of meekoelt zodra het draait; leeg = alleen deze zone |
| **Wachttijd voordat dit apparaat overneemt (minuten)** | hoe lang een bron in dat gebied al onbereikbaar moet zijn; standaard vijf minuten, nul is meteen |

### Buitengrenzen: half open

De ondergrens hoort bij het venster, de bovengrens niet. Twee aangrenzende
bronnen dekken zo de hele schaal, zonder gat en zonder overlap.

Wil je gas onder de 3 °C en de airco erboven, zet de grens dan **niet** op 3,0:

| Grens | 2,9 °C | 3,0 °C | 3,1 °C |
|---|---|---|---|
| beide op `3.0` | gas | **airco** | airco |
| beide op `3.1` | gas | **gas** | airco |

Zet de grens bij **elke** bron gelijk, en nooit verschillend — anders ontstaat
er een overlap waarin allebei mogen.

### Als een bron wegvalt: het gebied wordt overgenomen

Vul **Zones die dit apparaat mee bedient** in voor een apparaat dat meer dan één
kamer warm of koel maakt — een cv-ketel met radiatoren door het hele huis is het
gewone geval. Leeg laten betekent *alleen deze zone*, en dat is precies wat er
vóór deze instelling gebeurde; een installatie die het veld leeg laat merkt hier
dus niets van.

Staat het gebied er wél, dan gebeurt dit zodra een bron in dat gebied
onbereikbaar wordt:

- **dit apparaat neemt de taak over**, en het buitenvenster houdt hem daar niet
  van af. De scheiding gas/airco blijft gewoon staan, maar hij is geen reden meer
  om een huis koud te laten staan;
- **niets anders in dat gebied verwarmt of koelt nog** zolang dit apparaat
  draait. De apparaten die daardoor stilvallen melden `shared_source_took_over`.
  Ook een apparaat dat je zelf hebt aangezet gaat uit — het staat hier de
  natuurkunde in de weg en niet een buitenunit;
- **geen enkele kamer in het gebied schuift door naar haar volgende bron.**
  Anders staat er een elektrische kachel te stoken in een kamer die de ketel al
  warm maakt.

De kamer waarvan de bron wegviel blijft melden wat er werkelijk aan de hand is:
de melder *op reserve* gaat aan en de reden noemt het onbereikbare apparaat. Zo
blijft een kapotte thermostaat zichtbaar in plaats van weggepoetst.

**Wachttijd voordat dit apparaat overneemt** telt vanaf het moment dat het
apparaat onbereikbaar werd, zodat een integratie die aan en uit knippert de
brander niet elke paar minuten ontsteekt. Vijf minuten is de standaard, nul neemt
meteen over — en een moment dat niet te lezen is, bijvoorbeeld vlak na een
herstart, ook.

Een apparaat waarvoor **Dit apparaat automatisch aanzetten** uit staat telt
hier niet als trigger: de director zou het nooit zelf gestart hebben, dus als
het onbereikbaar wordt is er niets verloren en neemt niemand iets over. Een
handbediende slaapkamerairco waarvan de stekker eruit gaat zet dus niet het
hele huis op gas.

### Een apparaat dat je zelf aanzet

Zet **Dit apparaat automatisch aanzetten** uit voor een apparaat dat je met de
hand bedient (bijvoorbeeld een airco op een slaapkamer zonder
aanwezigheidssensor). De director:

- **zet hem nooit aan**, hoe koud of warm die kamer ook wordt;
- **laat hem staan** zoals jij hem zet;
- **zet hem alleen uit** als hij een taak draait die de gedeelde buitenunit
  niet toestaat.

Zit er een taak die alleen zo'n apparaat kan, dan meldt de integratie dat één
keer onder *Reparaties*. Bevestig je die melding, dan blijft hij weg — ook na
een herstart. Krijgt de zone er later een nieuwe handbediende taak bij, dan
volgt er opnieuw één melding.

## Stap 6 — Airco-circuits

Alleen nodig als binnenunits een buitenunit delen. Heeft elke unit zijn eigen
buitenunit, laat dit dan leeg.

| Instelling | Wat het doet |
|---|---|
| **Naam** | een label om circuits uit elkaar te houden |
| **Binnenunits** | welke `climate.*`-entiteiten aan deze buitenunit hangen. Neem ook units mee die de director niet beheert: die claimen de compressor ook |
| **Kan tegelijk verwarmen en koelen** | uit voor een gewone multi-split; aan voor een losse split of driepijps-VRF met warmteterugwinning |
| **Conflictbeleid** | wie wint als twee kamers tegengestelde taken willen |
| **Een zone die verliest mag lucht blijven circuleren** | aan = de verliezer gaat naar `fan_only` in plaats van uit, maar alleen als de unit die stand kent; anders gaat hij uit |
| **Pauze bij het wisselen van taak (seconden)** | hoe lang alles uit staat vóór de omschakeling |
| **Minimale looptijd voor een taakwissel (seconden)** | hoe lang een taak minstens moet hebben gedraaid voor de andere hem mag overnemen |
| **Rusttijd voordat een unit opnieuw mag starten (seconden)** | vertraagt alleen starten, nooit stoppen; standaard 180 seconden |
| **Maximaal aantal units tegelijk aan** | de capaciteitsgrens van de buitenunit; leeg = geen grens |

### Conflictbeleid

| Beleid | Gedrag |
|---|---|
| **Prioriteit** (standaard) | de zone met het laagste prioriteitsnummer wint |
| **Wie eerst was** | de taak die al draait houdt het circuit; een nieuwe aanvraag wacht |
| **Vraag** | de grootste afwijking van het setpoint wint |
| **Seizoen** | het seizoen bepaalt de taak; alles wat de andere kant op wil staat af |

### De voorrang, vanaf het circuit

Sla je een circuit op, dan kom je op **Prioriteiten op dit circuit**: de zones
die op deze buitenunit zitten, in de volgorde waarin ze nu winnen, met hun
nummer erachter. Kies er een om zijn voorrang te wijzigen. Het veld heet
**Voorrang op dit circuit**.

Dat is **hetzelfde veld** als *Voorrang op een gedeelde buitenunit* op het
zonescherm — twee ingangen, één instelling, dus de twee kunnen het nooit
oneens zijn. Hier zie je alleen meteen wie er tegenover wie staat. Twee zones
op één circuit mogen niet hetzelfde nummer hebben; het scherm weigert dat.

## Stap 7 — Gedeelde warmtebronnen

Een ketel of warmtepomp waar meerdere kamers op draaien via hun eigen klep.
Laat dit leeg als het systeem zijn eigen brander start zodra een klep erom
vraagt.

| Instelling | Wat het doet |
|---|---|
| **Naam** | een label om warmtebronnen uit elkaar te houden |
| **Climate-entiteit** | de ketel of warmtepomp zelf; mag niet óók een bron van een zone zijn, anders krijgt hij twee opdrachten |
| **Zones die hij bedient** | leeg = alle kamers |
| **Vaste doeltemperatuur** | leeg = hij volgt het warmste doel van de kamers die vragen |

De warmtebron draait zolang een kamer die hij bedient verwarmd wordt, en stopt
zodra er geen meer is.

## Stap 8 — Exclusieve groepen

Wil je dat twee apparaten **nooit** tegelijk draaien — een gasketel en een
warmtepomp bijvoorbeeld — vertrouw dat dan niet op de buitengrenzen alleen. Eén
achtergebleven waarde is genoeg om ze samen te laten aanslaan. Zet ze daarom in
een exclusieve groep: van de apparaten in één groep draait er altijd maar één.

Een **Groep** is de naam die je zo'n groep geeft, en **Apparaten in deze groep**
somt de apparaten op die erin zitten. Let op wat dat betekent: **één** apparaat
uit de groep tegelijk. Wil je
dat de gasketel geen enkele airco in de weg zit, maar dat twee airco's op
hetzelfde circuit wél samen mogen koelen, maak dan één groep per paar — gas met
de ene airco, gas met de andere.

Een groep gaat over het **apparaat**, niet over de kamer. Staat dezelfde
ketel onder drie kamers, dan hoef je hem maar één keer aan te vinken - waar je
hem ook vandaan kiest, hij telt overal. En twee kamers die om diezelfde ketel
vragen zitten elkaar niet in de weg: dat is één apparaat dat draait.

Een groep geldt ook voor apparaten die je zelf aanzet: komt een ander lid van de
groep aan de beurt, dan gaat het handbediende apparaat uit. En andersom: draait
zo'n apparaat al, dan bezet het de groep en wacht een ander lid.

## Stap 9 — Stiltevensters

Uren waarin de director **uit zichzelf niets begint**. Thuiskomen om elf uur
's avonds terwijl je zo naar bed gaat, hoeft het huis niet te laten opstoken.

Het is een rem op **beginnen**, niet op doorgaan:

- wat al draait blijft gewoon geregeld;
- zet je zelf iets aan, dan wordt dat opgepakt;
- wie al thuis was toen het venster begon, wordt niet stilgezet: die houdt
  het huis aan de gang, ook met een apparaat dat uit stond. Wie in een leeg huis
  ná het begin thuiskomt, blijft stil tot het venster afloopt.

Vensters mogen over middernacht lopen en kennen weekdagen. Een huishouden dat
doordeweeks om negen uur naar bed gaat en in het weekend om elf uur, zet er
twee:

| Stilte vanaf | Stilte tot | Dagen waarop dit geldt |
|---|---|---|
| 21:00 | 09:00 | ma di wo do zo |
| 23:00 | 09:00 | vr za |

Stel je geen vensters in, dan doet de rem niet mee.

Elk venster heeft daarnaast een vinkje **Dit is een vakantievenster**. Zo'n
venster geldt alleen zolang het vakantieschema aan staat, en vervangt dan de
gewone vensters; de weekdagen tellen er niet in mee. Zet je er geen enkel,
dan telt een vakantiedag als zaterdag.

## Stap 10 — Bewoners

Laat dit leeg voor een gebouw waar niemand gevolgd wordt; de
aanwezigheidspoorten worden dan overgeslagen in plaats van dat ze alles
tegenhouden.

| Instelling | Wat het doet |
|---|---|
| **Naam** | een label om bewoners uit elkaar te houden |
| **Aanwezigheidssensor** | meestal een `person.*`; zegt of deze bewoner thuis is |
| **Slaapsensor** | wanneer deze bewoner slaapt; leeg = slaap wordt niet bijgehouden |
| **Toestand die slapen betekent** | de stand die de slaapsensor meldt bij slapen |
| **Slaapsensor telt vanaf** | het begin van de uren waarin die sensor iets betekent; beide leeg = de klok rond |
| **Slaapsensor telt tot** | het einde van die uren; beide leeg = de klok rond |
| **Dagen van het slaapvenster** | op welke dagen dat venster geldt; leeg = elke dag |
| **Uitslapen tot** | tot hoe laat de slaapsensor 's ochtends nog telt; leeg = het slaapvenster is het hele verhaal |
| **Ochtenden waarop je uitslaapt** | de ochtenden zelf, niet de avonden ervoor; leeg = elke dag |
| **Ook op vakantiedagen uitslapen** | aan = geldt op elke dag die je vakantieagenda aanwijst |
| **Wacht op deze slaper tot** | tot hoe laat deze bewoner het huis tegenhoudt terwijl hij slaapt; leeg = hij houdt niemand tegen |
| **Dagen waarop gewacht wordt** | op welke dagen die uiterste tijd geldt; leeg = elke dag |
| **Ook op vakantiedagen op deze slaper wachten** | uit = de dagen hierboven gelden letterlijk; aan = de tijd geldt op elke vakantiedag |
| **Opstaan zet het huis pas aan vanaf** | vóór deze tijd telt deze bewoner niet als wakker en zet opstaan het huis niet aan; nooit op een vakantiedag; leeg = opstaan zet het huis altijd aan |
| **Dagen waarop opstaan het huis niet aanzet** | op welke dagen die tijd geldt; leeg = elke dag |

### Uitslapen, en waarom dat niet gewoon een langer slaapvenster is

Het slaapvenster doet twee dingen tegelijk: het zegt wanneer "telefoon op de
lader" betekent dat iemand in bed ligt, én het zet daarmee 's avonds het huis
uit zodra iedereen die thuis is naar bed gaat.

Trek je dat venster door tot een uur of één, dan telt de lader ook op een gewone
woensdag als slapen: wie om tien uur thuiskomt of thuis zit te werken, krijgt
een koud huis. Knip je het venster terug tot alleen het weekend, dan zet niets
het huis doordeweeks 's nachts nog uit en stookt het door tot iemand vertrekt.

Daarom staat het uitslapen apart. Het slaapvenster blijft de nacht — bij de
meesten iets als 21:00–08:00, elke dag. *Uitslapen tot* rekt alleen de ochtend
op, op de ochtenden die je aanvinkt. Let op dat verschil: een slaapvenster loopt
over middernacht en hangt daarom aan de dag waarop het begint, maar het
uitslapen hangt aan de ochtend zelf. Uitslapen op zaterdag is dus zaterdag.

Met het vinkje **Ook op vakantiedagen uitslapen** geldt het op elke dag die je
vakantieagenda aanwijst. Je zet *vakantie* in je agenda en het uitslapen gaat
vanzelf mee, zonder dat je ergens iets omzet.

Het uitslapen en de *uiterste opsta-tijd* doen verschillend werk en vullen
elkaar aan: uitslapen zegt hoe lang de slaapsensor geloofd wordt, de uiterste
tijd hoe lang het huis op een slaper wacht. Slapen jullie allebei door, dan
blijft het huis uit tot de eerste werkelijk opstaat — de uiterste tijd doet dan
niets, want er is niemand om voor te wachten.

### Thuiskomen is geen slapen

De slaapsensor kent opstaan, niet thuiskomen. Kom je binnen met je telefoon nog
aan de lader in de auto, dan is die melding ouder dan je thuiskomst en zegt hij
niets over nu. De integratie telt een slaapmelding daarom alleen als die van ná
de thuiskomst is: wie binnenkomt is wakker, tot hij zijn telefoon thuis opnieuw
op de lader legt.

### Wachten op de laatste slaper

Zonder uiterste tijd begint het huis zodra de eerste bewoner opstaat. Vul je er
een in, dan wacht het huis: staat er iemand op terwijl deze bewoner thuis nog
slaapt, dan gebeurt er niets. Na het ingevulde tijdstip vervalt dat wachten en
gaat het huis mee met wie wél op is.

Twee bewoners die allebei 11:00 invullen op zaterdag en zondag krijgen dus: de
een staat om 10:00 op en er gebeurt niets; wordt de ander om 10:30 wakker, dan
begint het om 10:30; slaapt die door, dan begint het om 11:00. Het werkt beide
kanten op — wie van de twee uitslaapt maakt niet uit.

Het wachten hoort bij de ochtend, niet bij de avond ervoor. Het begint pas als
iedereen die thuis is naar bed is geweest: gaat de één om elf uur slapen terwijl
de ander nog op is, dan gaat het huis voor wie op is gewoon door, ook na
middernacht. Is dat moment onbekend, bijvoorbeeld na een herstart terwijl iemand
op was, dan wacht het huis die ochtend op niemand. **Wacht op deze slaper tot**
doet dit vanzelf; er is niets extra's in te stellen.

Een bewoner die thuis is zonder slaapsensor slaapt nooit, en een huis met zo iemand
gaat nooit slapen: het wacht 's ochtends op niemand, en de rem **Opstaan zet het huis
pas aan vanaf** doet dan ook niets.

Dit staat los van het rooster. Een rooster zegt ook wanneer het huis weer *uit*
moet; deze tijd zegt alleen wanneer je niet langer op iemand hoeft te wachten.
Slaapt iedereen die thuis is, dan blijft het huis uit — dat is de slaappoort,
niet deze tijd, en het huis begint dus pas wanneer de eerste werkelijk opstaat.

**Een vakantiedag telt hier niet vanzelf als zaterdag**, anders dan bij de
roosters. De vakantie van de één is namelijk de werkdag van de ander: telde een
schoolvakantie als zaterdag, dan hield de uitslaper het huis op terwijl de ander
thuis zat te werken. De dagen betekenen hier dus letterlijk wat er staat. Wil
je dat er ook op een vrije doordeweekse dag op je gewacht wordt, vink dan *Ook
op vakantiedagen op deze slaper wachten* aan; dan geldt de tijd op elke
vakantiedag, ongeacht de weekdag. Een vakantie-zaterdag blijft hoe dan ook een
zaterdag.

Let op het slaapvenster: valt de uiterste tijd erbuiten, dan telt deze bewoner
op dat moment sowieso niet meer als slapend en houdt hij niemand tegen. Laat het
slaapvenster dus doorlopen tot na de uiterste tijd.

### Vroeg opstaan zonder het huis aan te zetten

Wie op een werkdag om kwart voor zes opstaat en om half zeven de deur uit gaat,
hoeft het huis niet aan te zetten. Vul bij die bewoner **Opstaan zet het huis pas
aan vanaf** in, bijvoorbeeld 07:00, en bij **Dagen waarop opstaan het huis niet
aanzet** maandag tot en met vrijdag. Staat hij daarvóór op, dan telt hij nog niet
als wakker. Is er niemand anders op, dan blijft het huis uit, met de reden *wie vroeg
opstaat, zet het huis nog niet aan*. Staat een ander op die deze rem niet heeft,
dan begint het huis gewoon.

Het is een rem op **beginnen**, net als het stiltevenster: draait een zone al, dan
blijft ze draaien. Op een vakantiedag geldt de rem nooit; een vinkje daarvoor is er
dus niet. Wie 's avonds laat nog op is, staat niet op zolang deze bewoner een
slaapvenster heeft: de rem geldt dan alleen na een nacht waarin iedereen die thuis was
naar bed is geweest. Zonder slaapvenster telt de slaapsensor de klok rond, en dan remt
de rem op de remdagen ook wie na middernacht nog op is. Binnen het gastenvenster
geldt de rem ook niet, en een vooruit-verzoek laat het huis altijd starten.

### Met de hand starten

Zet je zelf een apparaat aan terwijl je zone nog wacht op de laatste slaper, op
de opsta-rem of op het stiltevenster, dan neemt de director die kamer over: hij
regelt hem op binnen- en buitentemperatuur, met uit en weer aan, tot het wachten
vanzelf voorbij is. Dat werkt aan het apparaat zelf en met de knop
*Met de hand starten* per zone.

Alleen die drie remmen wijken. De hoofdschakelaar, een open raam, de
buitengrenzen, het seizoen, de kortcyclus en de circuits blijven gelden. Een
gedeelde ketel start elke zone die erop zit; een apparaat met *Dit apparaat
automatisch aanzetten* uit telt niet, want daar regelt de director het aanzetten
nooit. In een zone die nergens op wacht doet de knop niets. De handstart vervalt
ook bij slapen, een leeg huis of de volgende dag. Valt de slaap- of
aanwezigheidssensor even weg, dan blijft de handstart staan tot er weer een lezing is; in
de eerste leesbare ronde geldt de gewone regel weer. Valt de vakantieagenda weg,
dan blijft de handstart ook staan tot er weer een lezing is; de agenda telt alleen
mee als *Woord dat vakantie aangeeft* is ingevuld. De beslissing noemt de zone in het attribuut
`hand_starts`.

### Roosters

Na het opslaan van een bewoner stel je zijn roosters in:

| Instelling | Wat het doet |
|---|---|
| **Dit is een vakantievenster** | geldt alleen tijdens het vakantieschema en vervangt dan de gewone vensters |
| **Van** | het begin van het venster; mag over middernacht lopen |
| **Tot** | het einde van het venster |
| **Dagen** | leeg = elke dag |

Een bewoner zonder rooster doet niet mee aan de roosterpoort. Wie op een dag
geen venster heeft, houdt het huis die dag niet tegen.

### Slaapsensor: geen sensor, wel een knop?

Een knop (`button` of `input_button`) kan niet zeggen of je slaapt — zijn status
is het tijdstip van de laatste druk. Wat wél werkt is een `input_boolean` die je
met een knop omschakelt: maak de schakelaar, kies hem als slaapsensor met `on`
als slaapstand, en laat een knop hem omzetten. Wie wél een slaapsensor heeft
(een bed-sensor, een draadloze lader) gebruikt die: dat is nauwkeuriger.

Laat je de slaapsensor leeg, dan telt die bewoner nooit als slapend.

## Stap 11 — Deuren en ramen

Een opening die lang genoeg openstaat, zet de gekoppelde zones stil.

| Instelling | Wat het doet |
|---|---|
| **Naam** | een label om openingen uit elkaar te houden |
| **Sensor** | het deur-, raam- of dakraamcontact; een `binary_sensor.*`, `cover.*` of `sensor.*` |
| **Toestand die 'open' betekent** | voor een raamcontact meestal `on`, voor een dakraam of rolluik `open`; standaard `on` |
| **Zones die dit raakt** | leeg = de hele installatie |
| **Vertraging voordat er opgeschort wordt (seconden)** | leeg of 0 = meteen bij openen |

Kies je `open` als openstand, dan tellen ook `opening` en `closing` als open:
een rolluik dat onderweg is staat niet dicht.

**Een gedeeld apparaat volgt de vraag, niet de stilte.** Staat dezelfde ketel
als bron onder meerdere zones, dan stopt hij niet zodra één van die zones
stilgezet wordt: vraagt een andere zone op dat moment warmte, dan wint die vraag
en blijft de ketel branden. Een gesloten systeem heeft nu eenmaal geen manier om
de ene kamer wel te verwarmen en de andere niet.

Daarvoor staat op het lijstscherm van de openingen een tweede veld:

| Veld | Betekenis |
| --- | --- |
| **Apparaten die bij elke opening stilvallen** | leeg = alles blijft per zone geregeld |

Wat je daar aanvinkt valt stil zodra wélke opening in de installatie dan ook
openstaat, waar hij ook zit en met zijn eigen vertraging — terwijl al het andere
gewoon per zone geregeld blijft. Precies bedoeld voor de cv-ketel: die opening
aan **álle** zones koppelen zet ook de airco's in die kamers stil, het hele jaar
door, terwijl die per kamer horen te werken. Laat je het leeg, dan verandert er
niets aan hoe je installatie zich nu gedraagt.

De kamer noemt dan `opening_open_elsewhere` als reden, zodat je ziet waarom er
niets gebeurt. Twee dingen blijven zoals ze altijd waren: een zone met een
override en een handbediende bron worden niet aangestuurd, ook niet door deze
lijst.

Elke opening heeft een eigen id dat onzichtbaar in de opslag staat, en daar
hangt de overbruggingsschakelaar aan. Dat id blijft bestaan als je de sensor
vervangt; de **Naam** is alleen het label dat je zelf ziet. Had een opening nog
geen eigen id, dan is dat id de sensor en heet de schakelaar naar de naam die
de sensor zelf toont — verschijnt die pas later of hernoem je hem, dan volgt de
schakelaarnaam zonder herladen.

De schakelaar heet `switch.*_overbrugging_<opening>`. Aan = de director doet
alsof deze opening er niet is: zijn eigen zones en de huisbrede stop negeren
hem allebei. Er is geen looptijd, hij blijft aan tot je hem zelf uitzet. Staat
hij aan terwijl de opening werkelijk openstaat, dan meldt de director dat onder
*Reparaties*.

## Stap 12 — Opslaan en sluiten

Kies in het hoofdmenu **✅ Opslaan en sluiten**. Pas op dat moment wordt de
installatie weggeschreven.

Klopt er iets structureel niet — een zone zonder bruikbare bron, twee bronnen op
dezelfde entiteit, een buitenvenster dat niets toelaat — dan kom je op het scherm
**Er valt iets op**. Daar staat het veld **Wat nu** met twee keuzes:
*Deze wijzigingen bewaren en teruggaan* schrijft de installatie toch weg en gaat
terug naar het hoofdmenu; *← Verwerpen en teruggaan* laat je wijziging vallen en brengt
je terug om het aan te passen.

Het is een **waarschuwing, geen weigering**: een installatie mag met opzet
afwijkend zijn, en alleen jij weet of dat zo is. Dezelfde lijst staat zolang het
geldt ook onder **Reparaties**.

## Wat je in Home Assistant krijgt

Eén device per installatie, met daaronder:

| Entiteit | Waarvoor |
|---|---|
| `sensor.*_laatste_beslissing` | hoeveel zones bediend worden, met het volledige plan als attributen |
| `sensor.*_zou_<entity>_aansturen` | de stand waarin de director dit apparaat zou zetten — één sensor per apparaat |
| `sensor.*_afwijkingen` | hoeveel apparaten er nú anders staan dan het plan wil; 0 = director en huis zijn het eens |
| `sensor.*_goedkoopste_warmtebron` | welke bron een kWh warmte nu het goedkoopst levert (gas of elektriciteit), met beide kosten als attribuut; alleen aanwezig als gasprijs, stroomprijs en COP-curve zijn ingesteld. Alleen kijken: er wordt niets op gestuurd |
| `sensor.*_omslagtemperatuur_gas_en_airco` | de buitentemperatuur waaronder gas goedkoper is dan de airco, bij de prijzen van nu (met `verdict` als kenmerk: omslag, overal elektrisch of overal gas); alleen aanwezig als gasprijs, stroomprijs en COP-curve zijn ingesteld. Alleen kijken |
| `sensor.*_verwarmingsuren_gas` | een teller van de uren dat gas verwarmde (gas: de ketel; elektrisch: een airco); alleen aanwezig als gasprijs, stroomprijs en COP-curve zijn ingesteld; loopt alleen op, dus Home Assistant bewaart hem per uur als statistiek, naast de gasmeter en het airco-verbruik te gebruiken om de COP-curve te berekenen. Alleen kijken |
| `sensor.*_verwarmingsuren_elektrisch` | een teller van de uren dat elektrisch verwarmde (gas: de ketel; elektrisch: een airco); alleen aanwezig als gasprijs, stroomprijs en COP-curve zijn ingesteld; loopt alleen op, dus Home Assistant bewaart hem per uur als statistiek, naast de gasmeter en het airco-verbruik te gebruiken om de COP-curve te berekenen. Alleen kijken |
| `sensor.*_bron_<zone>` | welke bron deze zone bedient, met wat de zone wilde, kreeg en waarom |
| `binary_sensor.*_<zone>_geblokkeerd` | aan als een zone minder kreeg dan hij vroeg, of wilde draaien maar een omstandigheid haar tegenhield; de dichte poorten staan in de attributen |
| `binary_sensor.*_<zone>_op_reserve` | aan als een zone op een reserve-apparaat draait omdat de eerste keus onbereikbaar is |
| `binary_sensor.*_vastgelopen` | aan als een zone te lang op dezelfde wachtreden staat |
| `switch.*_director` | de hoofdschakelaar; uit = er wordt niets geregeld |
| `switch.*_vakantieschema` | laat elke dag als zaterdag tellen, of als het eigen vakantierooster |
| `switch.*_gastenmodus` | blijft regelen terwijl de bewoners weg zijn |
| `switch.*_override_<zone>` | geeft één zone volledig aan jou terug |
| `sensor.*_override_<zone>_verloopt` | wanneer de override van deze zone afloopt; een timerkaart telt er naartoe af |
| `switch.*_overbrugging_<opening>` | aan = deze opening telt nergens meer mee; niet voor zijn eigen zones, en niet voor de huisbrede stop |
| `number.*_prioriteit_<zone>` | de voorrang van deze zone; ook vanuit een automatisering te wijzigen |
| `number.*_vooruitduur` | hoe lang één druk op een vooruit-knop duurt |
| `number.*_gewenst_verwarmen` | tot welke temperatuur deze zone verwarmt; aanpunt en setpoint volgen |
| `number.*_gewenst_koelen` | tot welke temperatuur deze zone koelt; aanpunt en setpoint volgen |
| `number.*_dode_band_verwarmen` | hoever de kamer mag zakken voordat het verwarmen weer begint (onder *Configuratie*) |
| `number.*_dode_band_koelen` | hoever de kamer mag oplopen voordat het koelen weer begint (onder *Configuratie*) |
| `number.*_verschuiving_verwarmen` | graden erbij op de gewenste verwarmtemperatuur van alle zones tegelijk; +2 bij visite |
| `number.*_verschuiving_koelen` | graden erbij op de gewenste koeltemperatuur van alle zones tegelijk |
| `number.*_terugzetten_na_uren` | na zoveel uur valt alles wat hier gevraagd is terug op het menu; 0 = nooit |
| `switch.*_terugzetten_bij_slapen` | laat alles wat hier gevraagd is vervallen zodra het huis gaat slapen |
| `switch.*_terugzetten_bij_weg` | laat alles wat hier gevraagd is vervallen zodra iedereen weg is |
| `button.*_nu_terugzetten` | zet alle gewenste temperaturen in één keer terug op wat het menu zegt |
| `button.*_<zone>_vooruit` | laat deze zone vooruit verwarmen of koelen |
| `button.*_<zone>_met_de_hand_starten` | start deze zone met de hand door het wachten op slaper, opsta-rem of stiltevenster heen |
| `select.*_seizoen` | zet het seizoen met de hand op Automatisch, Zomer of Winter; de keuze overleeft een herstart |

De zone-entiteiten staan onder het apparaat van de zone (bijvoorbeeld *Zolder*), de huisbrede onder het apparaat
van de installatie. Hierboven staan de ID-patronen; het entiteit-ID volgt de naam, dus bij een zone staat de
zonenaam ervoor (bijvoorbeeld `number.zolder_gewenst_koelen`). Bestaande installaties houden hun oude entiteit-
ID's.

De namen van deze entiteiten worden vertaald, en Home Assistant leidt de
entiteit-ID van de naam af. Staat je Home Assistant in een andere taal, dan
heten ze daar anders; zoek dan op de naam zoals hij in de interface staat.

Daarnaast is er een downloadbare diagnose met de configuratie, de laatst
gelezen momentopname en het laatste plan.

De director beslist opnieuw bij **elke toestandswijziging** die er voor hem toe
doet — een temperatuur, een raam, een aanwezigheid, een override — en daarnaast
op de **klok**: een vaste herbeoordeling als vangnet, plus precies op de
momenten die hij zelf in de toekomst verwacht (het einde van een vertraging, een
rusttijd of een verzoek). Zo blijft een zone waar niets verandert met rust, en
grijpt hij toch in zodra een tijdsgrens verstrijkt.

## De schakelaars en knoppen

- **Hoofdschakelaar** (`switch.*_director`): uit = de director doet helemaal
  niets. Hij laat alles los en stuurt niets meer — ook geen uit-commando. Wat
  op dat moment draait blijft dus gewoon draaien; wil je alles uit, zet het
  dan zelf uit.
- **Gastenmodus** (`switch.*_gastenmodus`): er logeert iemand die niet gevolgd
  wordt, dus "huis leeg" zegt niets. Binnen het gastenvenster heft de
  gastenmodus ook het stiltevenster op. Slaap van wie thuis is blijft gelden, en
  buiten het gastenvenster nemen de gewone poorten het over.
- **Vakantieschema** (`switch.*_vakantieschema`): elke dag telt als zaterdag,
  of als het eigen vakantievenster. Gaat ook vanzelf aan zodra een ingestelde
  agenda een lopend item heeft met het trefwoord erin. Zonder trefwoord blijven
  de agenda's buiten beschouwing.
- **Override** (`switch.*_override_<zone>`): geeft één zone volledig aan jou.
  De director stuurt die zone dan niets meer — ook geen uit. De circuitregels
  blijven wel gelden voor de andere kamers. Hij blijft staan tot je hem zelf
  weer uitzet, ook door de nacht en door een leeg huis heen: het is een besluit
  dat je terugdraait, geen besluit van vanavond. Dat maakt hem bruikbaar om een
  zone dagenlang aan je eigen automatiseringen te laten. Een apparaat dat je
  bij het apparaat zélf uitzet vervalt wél bij bedtijd of een leeg huis; dat
  staat hieronder.
- **Overbrugging** (`switch.*_overbrugging_<opening>`): aan = deze opening
  bestaat niet voor de director. Hij blijft aan tot je hem zelf uitzet; staat
  hij aan terwijl de opening werkelijk openstaat, dan meldt de director dat
  onder *Reparaties*.
- **Vooruit-knop** (`button.*_<zone>_vooruit`) en **vooruitduur**
  (`number.*_vooruitduur`): zie hieronder.
- **Met de hand starten** (`button.*_<zone>_met_de_hand_starten`): start deze
  zone zelf terwijl het huis nog wacht; zie *Met de hand starten* bij Stap 10.

## Acties

| Actie | Waarvoor |
|---|---|
| `climate_director.evaluate` | nu opnieuw laten beslissen, zonder op een toestandswijziging te wachten |
| `climate_director.precondition` | vooruit verwarmen of koelen starten |
| `climate_director.cancel_precondition` | een lopend vooruit-verzoek afblazen |
| `climate_director.set_override` | een zone voor een looptijd overdragen, het apparaat zetten, en bij afloop de keuze uitvoeren (`turn_off` / `leave`) |
| `climate_director.clear_override` | een override van een zone beëindigen zoals de schakelaar dat doet: stil |

`climate_director.evaluate` is handig tijdens het inrichten. In schaduwmodus
voert hij nog steeds niets uit — hij herberekent alleen.

## De gewenste temperatuur instellen

De instellingen van een zone kennen per taak drie getallen: het setpoint, het aanpunt en de dode band. Ze één voor één
in het menu aanpassen is veel werk als er visite komt, dus biedt de director ze ook aan als entiteiten die je op een
dashboard zet. Wat je in het menu instelt blijft de standaard; wat je hier vraagt komt daar bovenop.

- **Per zone en taak**: `number.*_gewenst_verwarmen` en
  `number.*_gewenst_koelen` zijn de temperatuur waartoe de zone verwarmt of koelt. Aanpunt en
  setpoint volgen, zodat de getallen op elkaar aansluiten. `number.*_dode_band_verwarmen` en
  `number.*_dode_band_koelen` zeggen hoever de kamer mag afwijken voordat de taak weer begint.
- **Voor het hele huis**: `number.*_verschuiving_verwarmen` en `number.*_verschuiving_koelen`
  tellen graden op bij elke zone tegelijk, bovenop de gewenste temperatuur van die zone.
- **Per zone**: elke zone heeft ook een eigen `Verschuiving verwarmen` en `Verschuiving koelen`, die er
  bovenop komt. Samen met die van het hele huis is het maximaal ±5 °C: huis +5 en zone +5 geeft +5, niet +10.
- **Verwarmen en koelen blijven uit elkaar**: vraag je verwarmen hoger dan waar koelen begint, dan kapt de director
  het af net onder het koelpunt, met minstens een halve graad ertussen. De entiteit toont dan `capped_to_celsius` als
  attribuut en het logboek bevat een waarschuwing. Een zone met onbruikbare waarden valt terug op het menu.
- **Terugvallen**: `number.*_terugzetten_na_uren` telt vanaf de laatste wijziging, en 0
  betekent nooit. `switch.*_terugzetten_bij_slapen` en
  `switch.*_terugzetten_bij_weg` zijn optioneel, en
  `button.*_nu_terugzetten` doet het met de hand. Zonder deze blijven de waarden staan tot je ze
  zelf verandert; ze overleven ook een herstart.

Een dashboardvoorbeeld staat in [`docs/gewenste-temperatuur.md`](../gewenste-temperatuur.md).

## Vooruit verwarmen en koelen

De enige manier om een leeg huis te laten draaien, en met opzet de enige die je
met de hand moet aanzetten.

- **Met een knop**: elke zone heeft `button.*_<zone>_vooruit`. Hoe lang zo'n
  druk duurt staat in `number.*_vooruitduur` (standaard 60 minuten, een
  kwartier tot twee uur).
- **Met de actie**:

  ```yaml
  action: climate_director.precondition
  data:
    zone_ids: [<zone>]
    minutes: 45
  ```

**Belangrijk:** je zegt niet wát er moet gebeuren. Het verzoek opent alleen de
deur; daarna beslist de integratie precies zoals anders — de dode band kijkt of
het te koud of te warm is, het seizoen en de buitengrens per bron kiezen het
apparaat. Ligt de kamer al goed, dan blijft het apparaat uit.

Bij een vooruit-verzoek blijven de hoofdschakelaar, een override, de dode band,
het seizoen, de buitengrens per bron, ramen en deuren, het circuit en de
exclusieve groepen gewoon gelden. Overgeslagen worden: *iemand thuis*,
*wakker*, *rooster*, *aanwezigheid in de ruimte*, de buitengrens per zone en
het stiltevenster.

Een openstaand raam of een openstaande deur **weigert** een verzoek. Wie het
raam zelf openzette mag zeggen: toch doen.

```yaml
action: climate_director.precondition
data:
  zone_ids: [<zone>]
  minutes: 90
  ignore_openings: true
```

Eén grens die je niet kunt vergeten: **het verloopt vanzelf.** Vraag je langer
dan het ingestelde maximum, dan wordt je verzoek ingekort. Geen tijd opgeven
geeft het maximum; nul of minder wordt geweigerd, want dat is geen verzoek maar
een typefout.

Een verzoek gaat altijd voor, op elk uur van de dag. Alleen een openstaande
deur vraagt om bevestiging: zonder *Toch doen* weigert de deur het verzoek.

Afblazen kan met `climate_director.cancel_precondition`.

## Een override met een looptijd

De overrideschakelaar hierboven geeft een zone aan jou terug tot je hem zelf
weer uitzet. Wil je een zone een uur lang zelf zetten — "airco slaapkamer, één
uur op 18 °C" — dan is dat één actie, geen script met een timer ernaast:

```yaml
action: climate_director.set_override
data:
  zone_id: slaapkamer
  hvac_mode: cool
  temperature: 18
  minutes: 60
  when_done: turn_off
```

De actie doet drie dingen in dezelfde beslisronde: hij draagt de zone aan jou
over (de overrideschakelaar gaat aan), zet het apparaat op de gevraagde
**Stand** en **Temperatuur**, en onthoudt de **Looptijd**. Omdat overdracht en
stand samen gaan, kan de director je verzoek niet in de tussentijd weer
uitzetten. De looptijd overleeft een herstart.

| Veld | Betekenis |
|---|---|
| **Zone** (`zone_id`) | het id van de zone, zoals in de instellingen |
| **Stand** (`hvac_mode`) | `heat`, `cool`, `fan_only` of `off`; de zone kiest de bron met de meeste voorrang die die stand kan leveren |
| **Temperatuur** (`temperature`) | het setpoint, in de eenheid van je Home Assistant; weglaten = alleen de stand |
| **Looptijd** (`minutes`) | hoe lang; weglaten = de override vervalt nooit vanzelf, net als de schakelaar |
| **Bij afloop** (`when_done`) | `turn_off` (standaard): het apparaat gaat uit; `leave`: het blijft staan zoals het staat |

Bij afloop stuurt de director precies één commando volgens *Bij afloop* en
beslist daarna gewoon weer over de zone. Zet je de overrideschakelaar
tussendoor met de hand uit, of roep je `climate_director.clear_override` aan,
dan vervalt de looptijd stil: er gaat géén commando naar het apparaat, de
director neemt de zone weer over en zet het apparaat alleen uit als zijn eigen
beslissing dat nodig maakt. Een bron met *Dit apparaat automatisch aanzetten* uit
blijft dus draaien tot hij in de weg staat.

Dit is de vervanging van een dashboardknop met een timerscript: één knop, één
aanroep van `set_override`. Twee dingen om te weten: heeft de zone geen bron
die de gevraagde stand kan leveren, dan mislukt de aanroep met een foutmelding
die de zone en de stand noemt; en in schaduwmodus gaat de schakelaar wel om,
maar het apparaat niet — daar wordt niets uitgevoerd, ook dit niet.

En een **Temperatuur** die het apparaat niet aankan wordt naar de
dichtstbijzijnde grens gebracht: de director weigert niets, hij vraagt wat het
apparaat wél aanneemt.

## Een override met looptijd op het dashboard

**Wat je nodig hebt.** De voorbeelden hieronder gebruiken de custom card
**Simple Timer Card** (<https://github.com/eyalgal/simple-timer-card>), die in de
Marketplace staat: Instellingen → Marketplace → zoeken op "Simple Timer Card" →
Installeren → daarna de pagina verversen (ouder dan 2026.11: HACS → Frontend →
zoeken → Downloaden). Handmatig kan het ook: zet
`simple-timer-card.js` uit de nieuwste release in `config/www` en voeg als
dashboardresource `/local/simple-timer-card.js` toe met type `module`. De
integratie werkt ook zónder deze kaart — de eindtijdsensor is er hoe dan ook; de
kaart is alleen voor het dashboard.

`sensor.*_override_<zone>_verloopt` draagt het moment waarop de override van een
zone afloopt. Meer heeft een timerkaart niet nodig: met `mode: timestamp` leest
de kaart de toestand als eindtijd, en `unknown` betekent dat er niets af te
tellen valt — geen override, een override zonder looptijd, of een die net
vervallen is. Het attribuut `start_time` draagt het moment waarop de override
gezet is; dat is de standaard van `start_time_attr`, en de kaart gebruikt het
voor zijn voortgangsring.

Dit is dat dashboard: eerst een knop die de override start, daaronder de kaart met
de annuleerknop. Eén knop, één actie — dit is de knop die de oude timerscripts
vervangt, en je maakt er per gewenste duur één:

```yaml
type: vertical-stack
cards:
  - type: button
    name: Slaapkamer 1 uur koelen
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
      - entity: sensor.<apparaat>_override_slaapkamer_verloopt
        mode: timestamp
        name: Slaapkamer
        icon: mdi:timer
        buttons:
          - action:
              action: perform-action
              perform_action: climate_director.clear_override
            icon: mdi:close
            name: Annuleren
            show_when: [running, finished]
    show_timer_presets: false
    show_active_header: false
    expire_action: remove
    visibility:
      - condition: state
        entity: sensor.<apparaat>_override_slaapkamer_verloopt
        state_not: unknown
      - condition: state
        entity: sensor.<apparaat>_override_slaapkamer_verloopt
        state_not: unavailable
```

De presets van de kaart (`timer_presets`) werken hier niet: de kaart kan een
timestamp-sensor niet zelf starten — dat staat in de configuratiedocumentatie van
de kaart — en daarom staat de startknop er als aparte kaart naast.

De knop draagt geen `data`: `simple-timer-card` stuurt de sensor zelf als doel
mee, en `climate_director.clear_override` neemt dat aan. Dat is de tweede manier
om een zone te benoemen: naast **Zone** (`zone_id`) nemen beide acties ook
**Entiteit** (`entity_id`) aan — de overrideschakelaar
(`switch.*_override_<zone>`) of de eindtijdsensor van een zone. Een automatisering
kan dus wijzen naar wat ze al heeft, zonder de zone te noemen. Alleen een
override-entiteit van deze integratie telt; elke andere entiteit wordt met een
melding geweigerd.

Een override die al liep vóór je deze versie installeerde, heeft geen starttijd
in het statusbestand: de sensor laat zijn eindtijd wel zien, en alleen de
voortgangsring blijft tot het aflopen aan het begin staan.

## Zelf de baas

- **Een apparaat zelf uitzetten** (bij het apparaat of op de afstandsbediening)
  zet die zone stil. De director zet hem niet twee seconden later weer aan. De
  zone doet weer mee zodra je hem zelf aanzet, zodra er iemand thuiskomt in een
  leeg huis, zodra iedereen die thuis is naar bed gaat, of zodra het de volgende
  dag is (na middernacht).
- **Een apparaat een paar uur met de hand aanzetten** doe je met
  `climate_director.set_override` (zie hierboven): één aanroep zet de zone over
  én het apparaat, en na de looptijd ruimt de director zelf op. Een script
  ernaast dat het apparaat rechtstreeks zet werkt alleen als je die zone zolang
  met de override aan jezelf teruggeeft; zonder override rekent de director bij
  de eerstvolgende evaluatie zijn eigen plan door en zet hij je apparaat weer
  uit. Een apparaat met *Dit apparaat automatisch aanzetten* uit heeft die
  override niet nodig.
- **Een kamer die je altijd zelf bedient**: maak er tóch een zone van (anders
  weet de integratie niet van dat apparaat af), kies als binnentemperatuursensor
  de `climate.*`-entiteit van het apparaat zelf, en zet bij de bron *Dit
  apparaat automatisch starten* uit.

## Een schaduwrun beoordelen

Drie sensoren maken een schaduwrun achteraf beoordeelbaar:

- **`sensor.*_afwijkingen`** is het kerngetal. Nul betekent dat de director het
  eens is met wat er op dat moment draait. Een korte piek is normaal; een
  waarde die blijft staan is een echt meningsverschil. Zet deze sensor in een
  geschiedenisgrafiek.
- **`sensor.*_zou_<entity>_aansturen`** leg je naast de geschiedenis van de
  `climate`-entiteit met dezelfde naam. Twee lijnen die elkaar volgen = de
  director besloot hetzelfde als je automatiseringen.
- **`sensor.*_bron_<zone>`** en **`binary_sensor.*_<zone>_geblokkeerd`**
  vertellen daarna *waarom*: welke bron gekozen werd, en welke poort een zone
  tegenhield.

## Blueprints en meldingen

Climate Director stuurt zelf geen berichten. Waar een melding heen gaat, hoe
hij klinkt en of hij 's nachts mag komen, verschilt per huishouden. In plaats
daarvan zet de integratie gebeurtenissen en melders klaar waar je je eigen
automatisering aan hangt. Drie daarvan zou je niet moeten overslaan:

| Blueprint | Waarom je hem niet kunt missen | Importlink |
|---|---|---|
| **Bewaking** | meldt stil falen: een zone die vastzit, of een zone die op een duurder reserve-apparaat draait | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/monitoring.yaml` |
| **Geweigerd vooruit-verzoek** | je drukte op een knop en er gebeurde niets; deze meldt het, met een knop *Toch doen* | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/precondition_refused.yaml` |
| **Wat er besloten is** | het handigste gereedschap bij het instellen en bij een schaduwrun | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/decisions.yaml` |

Importeren gaat via **Instellingen → Automatiseringen en scènes → Blueprints →
Blueprint importeren**, met de link hierboven.

> **Importeren alleen is niet genoeg.** Een blueprint is een sjabloon; er
> luistert pas iets zodra je er een automatisering van maakt. Doe dat meteen na
> het importeren.

Zolang er niemand naar een geweigerd vooruit-verzoek luistert, staat daar een
reparatiemelding over in Home Assistant. Die verdwijnt vanzelf zodra er een
automatisering op die gebeurtenis staat.

De melding van **Wat er besloten is** staat standaard in gewone taal: de
integratie bouwt de zin zelf op, in de taal van je interface, met de kamer, wat
er gebeurt, het apparaat bij de naam die jij het gaf en de reden als gewone zin
— bijvoorbeeld *Woonkamer: gaat verwarmen met Cv-ketel op 23.0 °C — de kamer
vraagt erom.* Het veld *Bericht / Message* blijft een sjabloon: laat je het met
rust, dan krijg je die zin, en schrijf je er je eigen tekst, dan houd je die. De
reden zelf blijft in beide gevallen de stabiele waarde om op te filteren. Het event
`climate_director_decision` draagt die vier velden kant-en-klaar mee —
`reason_text`, `action_text`, `source_name` en `message` — zodat een
automatisering zonder sjablonen een leesbare melding kan maken; `reason` blijft
het filterwoord en `reason_text` is diezelfde reden als gewone zin.

Wil je alleen horen wanneer er werkelijk iets verandert, vul dan in de blueprint
*Alleen deze acties / Only these actions* in. Het event draagt daarvoor het vaste
veld `action`, met één van vijf waarden: `heat` (*gaat verwarmen*), `cool` (*gaat
koelen*), `off` (*gaat uit*), `stays_off` (*blijft uit*) of `left_alone` (*wordt
met rust gelaten*). Kies je alleen `off`, dan krijg je een melding zodra een
apparaat uitgaat, met de reden erbij, en niet telkens wanneer een kamer uit
blijft. Laat je dat veld leeg, dan krijg je elke actie.

## Problemen oplossen

- **`binary_sensor.*_vastgelopen`** gaat aan als een zone te lang op dezelfde
  wachtreden staat (standaard na 15 minuten) — en alleen daarvoor. Een volle
  buitenunit telt niet mee: die loopt pas leeg als een andere kamer ophoudt met
  vragen, en dat mag uren duren. Die kamer staat wél als geblokkeerd te boek.
  In het attribuut `unusable_entities` staat daarnaast welke ingestelde
  entiteiten niet te lezen zijn — verkeerd getikt, verwijderd, of tijdelijk
  `unavailable`, en ook een sensor die wel leesbaar is maar geen getal oplevert
  (`no number`). Dat zet de melder niet aan; daar komt na vijf minuten een
  reparatiemelding voor.
- **`binary_sensor.*_<zone>_op_reserve`** gaat aan als een zone draait op een
  bron die niet de eerste keus was, omdat de eerste keus onbereikbaar is. De
  kamer wordt gewoon warm — en precies daarom merk je zonder melder niets tot
  de energierekening komt.
- **Reparatiemeldingen** onder *Reparaties* tonen structurele fouten in de
  configuratie. De zones die kloppen worden ondertussen gewoon geregeld; één
  stukke zone legt de installatie niet stil.
- **Een entiteit die vijf minuten lang niet te lezen is** komt er ook bij te
  staan, met de lijst erbij. Dat is geen fout in de configuratie maar in de
  werkelijkheid: een sensor met een lege batterij, een apparaat dat van het net af is, of
  een entiteit die hernoemd is. De wachttijd houdt een korte hapering bij een
  herstart eruit. Juist bij een onleesbare binnentemperatuur telt dit, want dan
  laat de director een draaiend apparaat met rust en houdt dat apparaat zijn
  buitenunit op zijn taak.
- **Een rol die een stand vraagt die het apparaat niet kan** komt er na vijf
  minuten ook bij te staan. Denk aan een bron met rol *verwarmen en koelen* op
  een unit die alleen `heat` en `off` meldt: de director slaat hem voor koelen
  over, en van buiten lijkt dat op een kamer die niets hoeft. Controleer de rol
  bij *Configureren*, of de `hvac_modes` van het apparaat bij
  *Ontwikkelhulpmiddelen*.
- **Een apparaat dat zijn commando niet uitvoert** meldt zichzelf na ongeveer
  tien minuten. De director vraagt dan al die tijd hetzelfde en het apparaat
  blijft iets anders melden: de aanroep wordt aangenomen en er gebeurt niets, of
  het apparaat zet zichzelf meteen terug. Kijk of het apparaat bereikbaar is, of
  het de stand aanneemt, en of iets anders het terugzet — een thermostaatrooster
  of een andere automatisering. In schaduwmodus komt deze melding nooit: daar
  wordt met opzet niets uitgevoerd.
- **Een bewaarde toestand die opzij is gezet** meldt zich ook onder
  *Reparaties*. In het opslagbestand staan de lopende vooruit-verzoeken en de
  apparaten die je met de hand hebt uitgezet. Is dat bestand onleesbaar, dan
  wordt het hernoemd en begint de director met een lege toestand: die
  verzoeken en uitzettingen zijn weg, de rest van je installatie niet. Wil je
  ze terug, zet het bestand dan uit een back-up terug en herlaad de integratie.
- **Slaapinstellingen zonder slaapsensor** — een slaapvenster, uitslapen of uiterste tijd zonder slaapsensor kan
  nooit werken; de melding noemt welke instellingen dood zijn. Zet een slaapsensor of haal die instellingen weg.
- **Een venster dat nooit opengaat** — begin en eind vallen samen; de melding noemt het venster. Kies een ander
  begin- of eindtijdstip.
- **Een half gastenvenster** — er is maar één uiteinde ingevuld, dus de gastenmodus geldt de hele dag. Vul beide
  uiteinden in of laat het venster leeg.
- **Een cover met de verkeerde openingsstand** — een cover meldt `open`; staat de stand op iets anders, dan telt
  hij nooit als open. Zet de openingsstand op `open`.
- **Een vastlooptijd onder de ingestelde rust** — de vastloopmelder gaat af terwijl een circuit of bron zijn
  rust neemt. Zet de vastlooptijd hoger dan de rust of verlaag de rust.
- **De roosterpoort zonder rooster op een weekdag** — op die dag kan niets starten; de melding noemt de
  weekdagen. Vul een gewoon rooster in of zet de roosterpoort uit.
- **Een bron zonder automatisch aanzetten in het gebied van een ketel** — staat *Dit apparaat automatisch aanzetten*
  uit en valt de bron onder de *Zones die dit apparaat mee bedient* van een ketel, zonder dat de twee in één
  exclusieve groep staan, dan houdt niets de bron tegen terwijl de ketel draait; de melding noemt de bron en de
  ketel. Zet ze in één exclusieve groep.
- **Een ketel onder meer dan één zone zonder gebied** — een bron met *Alleen verwarmen* die onder twee of meer zones
  staat, terwijl nergens *Zones die dit apparaat mee bedient* is ingevuld: zonder gebied houdt niets een ander
  apparaat tegen om naast de ketel te draaien. De melding noemt het apparaat. Vul de zones in die de ketel mee bedient.
- **De diagnose** (downloaden bij de integratie) bevat de configuratie, de
  laatst gelezen momentopname en het laatste plan. Met die drie is elke
  beslissing exact na te spelen.

Onder **Reparaties** kun je deze meldingen tegenkomen, met wat ze betekenen en wat je eraan doet:

- **Climate Director: <count> opening(en) van <name> zijn overbrugd terwijl ze openstaan**
  — je hebt een opening overbrugd terwijl hij echt openstaat; sluit de opening of
  zet de overbrugging uit.
- **Climate Director: <count> apparaat/apparaten van <name> voeren hun commando niet uit**
  — een apparaat neemt de aanroep aan maar verandert niet; kijk of het bereikbaar
  is en of iets anders het terugzet.
- **Climate Director: <name> moest zijn bewaarde toestand opzij zetten** — het
  opslagbestand was onleesbaar en is hernoemd; verzoeken en handmatige
  uitzettingen van vóór de herstart zijn weg, zet het bestand terug uit een
  back-up als je ze nodig hebt.
- **Climate Director: <name> heeft een configuratieprobleem** — de installatie
  klopt structureel niet; de zones die wel kloppen worden gewoon geregeld, loop
  de configuratie na.
- **Climate Director: <name> heeft handbediende taken** — een zone heeft alleen
  bronnen die niet vanzelf starten; zet *Dit apparaat automatisch aanzetten* aan of bevestig de
  melding.
- **Niemand hoort een geweigerd vooruit-verzoek** — er is geen automatisering op
  het weigerings-event; importeer de blueprint *Geweigerd vooruit-verzoek*
  (`precondition_refused.yaml`) en maak er een automatisering van.
- **Climate Director: <name> zet een seizoen dat <count> taak/taken buitensluit**
  — het seizoen staat op een seizoen waarin een ingestelde taak nooit mag
  draaien; zet het seizoen of de taak bij.
- **Climate Director: <name> kan <count> entiteit(en) niet lezen** — een
  ingestelde entiteit bestaat niet, is weg of levert geen getal; corrigeer de
  entiteit of breng de sensor terug.
- **Climate Director: <name> vraagt een stand die <count> apparaat/apparaten niet kunnen draaien**
  — een rol vraagt een stand die het apparaat niet meldt; pas de rol aan of kies
  een ander apparaat.

## Bekende beperkingen

- De schaduwmodus is er om de director op jouw installatie eerst een paar
  weken te laten meekijken voordat hij iets mag schakelen. Beoordeel elke ronde
  aan de hand van de schaduwrun: wat in het ene huis bewezen is, is dat in het
  jouwe nog niet.
- Een apparaat **zonder circuit** kan een eigen rusttijd hebben: het veld
  **Rusttijd voordat dit apparaat opnieuw mag starten (seconden)**
  (`min_cycle_time` per bron). Die wordt niet vanzelf ingevuld: stel hem met de
  hand in bij elke bron zonder circuit.
- Eén binnensensor per zone: de hele zone volgt die ene meting.
- Droogstand is geen eigen taak van de director.
- Neerslag telt als ja/nee: er is geen drempelwaarde.

## Gebruiksscenario's

De integratie kent drie vormen:

1. **Gas per zone.** Elke zone heeft een eigen cv-ketel of gaskachel als bron.
2. **Eén multi-split.** Meerdere zones hangen aan hetzelfde airco-circuit, met
   een prioriteit per zone.
3. **De combinatie.** Airco-circuits voor de kamers, een gedeelde warmtebron
   (zoals een ketel) voor de rest.

## Woordenlijst van de interface

De schermen en knoppen gebruiken de woorden hieronder. Ze staan hier bij
elkaar omdat de tekst hierboven ze niet allemaal letterlijk noemt.

| Woord | Scherm |
|---|---|
| Dit circuit verwijderen | Airco-circuit |
| Circuit | Airco-circuits |
| Deze groep verwijderen | Exclusieve groep |
| Deze warmtebron verwijderen | Gedeelde warmtebron |
| Warmtebron | Gedeelde warmtebronnen |
| Deze opening verwijderen | Opening |
| Opening | Deuren en ramen |
| Dit venster verwijderen | Stiltevenster |
| Deze bewoner verwijderen | Bewoner |
| Deze bron verwijderen | Bron |
| Dit rooster verwijderen | Rooster |
| Deze zone verwijderen | Zone |

## Talen

De uitleg onder elk invoerveld volgt de taal van je Home Assistant.
Meegeleverd: Nederlands, Engels, Duits, Frans, Spaans en Arabisch.

[![Koop me een koffie op Ko-fi](https://img.shields.io/badge/Ko--fi-Koop%20me%20een%20koffie-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)
