# Climate Director — Installationsanleitung (Deutsch)

[![Kauf mir einen Kaffee auf Ko-fi](https://img.shields.io/badge/Ko--fi-Kauf%20mir%20einen%20Kaffee-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)

Diese Anleitung erklärt Schritt für Schritt, wie du Climate Director
installierst und einrichtest. Geh die Schritte einfach von oben nach unten
durch; jeder Schritt baut auf dem vorherigen auf.

## Inhalt

- [Was ist Climate Director](#was-ist-climate-director)
- [Was du brauchst](#was-du-brauchst)
- [Schritt 1 — Installieren](#schritt-1--installieren)
- [Schritt 2 — Die Integration hinzufügen](#schritt-2--die-integration-hinzufügen)
- [Das Hauptmenü](#das-hauptmenü)
- [Schritt 3 — Allgemeine Einstellungen](#schritt-3--allgemeine-einstellungen)
- [Schritt 4 — Zonen](#schritt-4--zonen)
- [Schritt 5 — Quellen](#schritt-5--quellen)
- [Schritt 6 — Klimakreise](#schritt-6--klimakreise)
- [Schritt 7 — Gemeinsame Wärmequellen](#schritt-7--gemeinsame-wärmequellen)
- [Schritt 8 — Exklusive Gruppen](#schritt-8--exklusive-gruppen)
- [Schritt 9 — Ruhefenster](#schritt-9--ruhefenster)
- [Schritt 10 — Bewohner](#schritt-10--bewohner)
- [Schritt 11 — Türen und Fenster](#schritt-11--türen-und-fenster)
- [Schritt 12 — Speichern und schließen](#schritt-12--speichern-und-schließen)
- [Was du in Home Assistant bekommst](#was-du-in-home-assistant-bekommst)
- [Die Schalter und Tasten](#die-schalter-und-tasten)
- [Aktionen](#aktionen)
- [Die Komforttemperatur einstellen](#die-komforttemperatur-einstellen)
- [Vorbereiten und Vorkühlen](#vorbereiten-und-vorkühlen)
- [Eine Übersteuerung mit Laufzeit](#eine-übersteuerung-mit-laufzeit)
- [Eine Übersteuerung mit Laufzeit auf dem Dashboard](#eine-übersteuerung-mit-laufzeit-auf-dem-dashboard)
- [Selbst das Kommando übernehmen](#selbst-das-kommando-übernehmen)
- [Einen Schattenlauf beurteilen](#einen-schattenlauf-beurteilen)
- [Blueprints und Meldungen](#blueprints-und-meldungen)
- [Probleme lösen](#probleme-lösen)
- [Bekannte Einschränkungen](#bekannte-einschränkungen)
- [Anwendungsfälle](#anwendungsfälle)
- [Wörterliste der Oberfläche](#wörterliste-der-oberfläche)
- [Sprachen](#sprachen)
## Was ist Climate Director

Climate Director ist eine Home-Assistant-Integration, die vorhandene
Klimageräte steuert. Die Integration besitzt selbst keine Hardware und
dirigiert die `climate`-Entitäten, die du bereits hast — einen
Gas-Brennwertkessel, eine Wärmepumpe, Klimaanlagen. In jedem Moment berechnet sie einen einzigen
stimmigen Endzustand für das ganze Haus und setzt ihn in Service Calls um.

**Der Schattenmodus ist standardmäßig an.** Die Integration berechnet dann
jede Entscheidung und zeigt, was sie getan hätte, steuert aber nichts an. So
kannst du sie wochenlang neben deinen bestehenden Automatisierungen mitlaufen
lassen und erst umsteigen, wenn du ihr vertraust.

Drei Begriffe bilden die Grundlage:

| Begriff | Bedeutung |
|---|---|
| **Zone** | Ein Raum. Beschreibt *was du willst*: Zieltemperatur, wann Heizen oder Kühlen beginnen darf und in welcher Jahreszeit. |
| **Quelle** | Ein Gerät, das eine Zone bedienen kann, mit einer Aufgabe (Heizen, Kühlen oder beides), einer Vorzugsreihenfolge und einem Außentemperaturfenster. |
| **Klimakreis** | Ein Außengerät mit den Innengeräten, die daran hängen. Beschreibt *was technisch gleichzeitig geht*. |

Die Faustregel für ein gemeinsames Außengerät: Alle Innengeräte an einem
Kreis tragen dieselbe Aufgabe — Heizen, Kühlen, Aus oder nur Lüften. Zwei
Innengeräte an einem Außengerät können also nicht gleichzeitig das eine heizen
und das andere kühlen. Climate Director weiß, welche Geräte zusammengehören,
und löst diesen Konflikt für dich.

## Was du brauchst

| Entität | Erforderlich | Wofür |
|---|---|---|
| Eine `climate.*` pro Zone | **ja** | ohne Gerät gibt es nichts zu steuern |
| Ein Temperatursensor pro Zone | **ja** | ohne Messwert kann die Integration zu kalt nicht von zu warm unterscheiden; eine `climate.*` mit `current_temperature` geht auch |
| `sensor.*` oder `weather.*` Außentemperatur | nein | nur nötig, wenn du Grenzen auf die Außentemperatur setzt — Gas unter 3 °C, Wärmepumpe darüber, zum Beispiel |
| `weather.*` oder `sensor.*` Niederschlag | nein | nur wenn Niederschlag die „Fenster-öffnen“-Grenze aufheben darf |
| `person.*` oder `device_tracker.*` pro Bewohner | ja, sobald du Bewohner anlegst | sonst kann dieser Bewohner nie zu Hause sein |
| Ein Schlafsensor pro Bewohner | nein | ohne ihn zählt niemand jemals als schlafend |
| `binary_sensor.*` Anwesenheit pro Zone | nur wenn eine Zone auf *den Raum selbst* läuft | dann ist es das einzige Tor der Zone |
| `binary_sensor.*`, `cover.*` oder `sensor.*` Tür, Fenster oder Dachfenster | nein | setzt die verbundenen Zonen aus, solange es offen ist |
| `calendar.*` | nein | schaltet den Urlaubsplan von selbst ein; funktioniert nur mit einem Stichwort |
| Eine Jahreszeiten-Entität | nein | nur wenn du die Jahreszeit nicht aus dem Monat ableiten willst |

Helfer musst du dafür nirgends anlegen. Alle Schalter und Regler erstellt die
Integration selbst.

**Einheit:** Die Integration folgt dem Einheitensystem von Home Assistant. Du
musst nichts umrechnen: Messwerte und Sollwerte erscheinen in der Einheit, die
du in Home Assistant eingestellt hast.

Eine Entität, die ihre eigene Einheit nennt, wird in dieser Einheit gelesen —
ein Sensor über `unit_of_measurement`, eine Wetterquelle über
`temperature_unit`. Genau das brauchst du bei einem Sensor ohne
`device_class: temperature`: den rechnet Home Assistant selbst nicht um.

## Schritt 1 — Installieren

**Mindestversion:** Home Assistant **2025.3** oder neuer. Die Integration fügt
ihre Entitäten über `AddConfigEntryEntitiesCallback` hinzu, und diese API gibt
es seit 2025.3.

**Über den Marketplace** (Home Assistant 2026.11 oder neuer, empfohlen):

1. Gehe zu **Einstellungen → Marketplace**.
2. Wähle oben rechts **Add from link**.
3. Gib `Sarnog/ha-climate-director` ein und wähle **Add**. Beim ersten Mal
   bittet der Marketplace darum, GitHub zu verbinden; das ist für eigene
   Repositories nötig. Fragt er nach dem Typ, wähle **Integration**.
4. Öffne das Repository, installiere **Climate Director** und starte Home Assistant neu.

**Über HACS** (Home Assistant älter als 2026.11):

1. Öffne HACS.
2. Gehe oben rechts auf die drei Punkte und wähle **Benutzerdefinierte
   Repositories**.
3. Füge diese URL mit der Kategorie **Integration** hinzu:

   ```
   https://github.com/Sarnog/ha-climate-director
   ```

4. Suche in HACS nach **Climate Director**, installiere und starte Home
   Assistant neu.

**Manuell:**

1. Lade dieses Repository herunter oder klone es.
2. Kopiere den Ordner `custom_components/climate_director` in den Ordner
   `custom_components` deiner Home-Assistant-Konfiguration.
3. Starte Home Assistant neu.

## Schritt 2 — Die Integration hinzufügen

1. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen**.
2. Suche **Climate Director** und wähle ihn.
3. Gib der Installation einen **Namen**. Dieser Name wird der Titel und steht
   vor dem Namen jeder Entität, die die Integration erstellt.
4. Lass den **Schattenmodus** an. So schaust du erst zu, bevor wirklich etwas
   gesteuert wird.
5. Speichere. Die Installation erscheint auf dem Tab **Integrationen**.

Alles Weitere baust du unter **Konfigurieren** bei dieser Integration auf.

## Das Hauptmenü

Unter **Konfigurieren** findest du das Hauptmenü, in dieser Reihenfolge:

| Menü | Wofür |
|---|---|
| **Allgemeine Einstellungen** | Außentemperatur, Jahreszeit, Tore, Fenster, Kalender, Schattenmodus |
| **Zonen und Quellen** | pro Raum: Temperatur, Ein- und Ausschaltpunkte und die zugehörigen Geräte |
| **Klimakreise** | welche Innengeräte sich ein Außengerät teilen |
| **Gemeinsame Wärmequellen** | ein Kessel oder eine Wärmepumpe, an dem/der mehrere Räume hängen |
| **Exklusive Gruppen** | Geräte, die nie gleichzeitig laufen dürfen |
| **Ruhefenster** | Stunden, in denen der Director von sich aus nichts beginnt |
| **Bewohner** | wer zu Hause ist, wer schläft, und jedermanns Zeitplan |
| **Türen und Fenster** | welche Öffnungen welche Zonen stilllegen |
| **✅ Speichern und schließen** | erst hier wird wirklich alles gespeichert |

Zwei Dinge machen das Menü angenehm:

- Jeder Bildschirm endet mit **Wenn du hier fertig bist**, mit der Wahl *Diese
  Änderungen behalten und zurück* oder *Verwerfen und zurück*.
- Jede Auswahlliste hat eine Zeile **← Zurück zum Hauptmenü**.

Es gibt also keine Sackgasse. Zurückgehen geht immer, auch mit einem halb
ausgefüllten Bildschirm — was du eingetippt hast, geht dann verloren. Und es
wird **nichts** gespeichert, bis du im Hauptmenü **Speichern und schließen**
wählst.

## Schritt 3 — Allgemeine Einstellungen

| Einstellung | Was sie tut |
|---|---|
| **Außentemperatursensor** | speist jede Außengrenze. Ohne Sensor gilt jede gesetzte Grenze als nicht erreicht und die Installation steht still |
| **Totzone der Außentemperatur** | wie viele Grad eine laufende Betriebsart über ihre Außengrenze hinaus weiterlaufen darf, bevor gewechselt wird; standardmäßig 0,5, null schaltet sie ab |
| **Heizungsanlage** | *Zentral* oder *Pro Zone*, siehe unten |
| **Herkunft der Jahreszeit** | woher die Jahreszeit kommt: der Monat, eine Entität oder fest Sommer/Winter |
| **Jahreszeit-Entität** | nur nötig, wenn die Quelle auf *Entität* steht; auch die eingebaute `season.*`-Entität ist wählbar. Steht die Quelle auf *Entität* ohne gewählte Entität, verweigert der Bildschirm das Speichern: die Jahreszeit bleibt dann unbekannt und jede Aufgabe mit einer Jahreszeitenbeschränkung tut nichts |
| **Hemisphäre** | welche Monate als Sommer zählen, wenn die Jahreszeit aus dem Monat kommt: Nord April–September, Süd Oktober–März |
| **Wer zu Hause ist, muss wach sein** | an = das Haus wartet auf jemanden zu Hause *und* wach; aus = Schlaf zählt nicht |
| **Der Zeitplan eines Bewohners muss offen sein** | an = das Haus wartet auf das erste Zeitfenster; aus = Anwesenheit allein entscheidet |
| **Urlaubskalender** | welche Kalender Urlaub ankündigen dürfen; mehrere erlaubt |
| **Wort, das Urlaub kennzeichnet** | das Stichwort, das ein Ereignis tragen muss; leer = Kalender werden ignoriert |
| **Maximale Vorbereitungszeit (Minuten)** | die Obergrenze einer einzelnen Anforderung; Standard 120 Minuten |
| **Gästemodus ab** | Beginn des Fensters, in dem der Gästemodus gilt; leer = den ganzen Tag |
| **Gästemodus bis** | Ende dieses Fensters; beide leer = den ganzen Tag |
| **Tage des Gästemodus** | an welchen Wochentagen dieses Fenster gilt; leer = jeder Tag |
| **Zone gilt als festgefahren nach (Minuten)** | nach wie vielen Minuten Wartezeit eine Zone als festgefahren gilt; 0 schaltet den Sensor aus |
| **Niederschlagsquelle** | eine `weather.*`- oder `sensor.*`-Entität, die sagt, ob Niederschlag fällt; leer = die Niederschlagsregel macht nicht mit |
| **Zustände, die als Niederschlag zählen** | welche Zustände dieser Entität Niederschlag bedeuten; standardmäßig Regen, Schnee und Hagel |
| **Wie lange Niederschlag weiter zählt (Minuten)** | Nachlaufzeit nach dem Aufhören des Niederschlags; Standard 15 Minuten |
| **Schattenmodus** | an = alles durchrechnen, nichts steuern |

### Energie und Kosten

Vergleiche, was eine kWh Wärme aus Gas und aus den Klimageräten kostet. Gib Strom und Gas je einen festen Preis oder
einen Sensor und trage die COP-Kurve ein, um den Vergleich einzuschalten. Mit Nach Kosten schalten wählt die
günstigste Quelle auch wirklich, welches Gerät heizt; ohne schaut der Sensor *Günstigste Wärmequelle* nur zu.

| Einstellung | Was sie tut |
|---|---|
| **Entität Strompreis** | der aktuelle Preis einer kWh Strom, zum Beispiel aus einem dynamischen Tarif; hat Vorrang vor dem festen Preis, solange der Sensor eine Zahl liefert |
| **Fester Strompreis (pro kWh)** | fester Preis pro kWh Strom; gilt, wenn es keinen Sensor gibt oder er nichts liefert; 0 = nicht eingestellt |
| **Entität Einspeisepreis** | der Preis, den du für eine eingespeiste kWh bekommst; gilt bei Solarüberschuss als Strompreis; mit auch leerem festem Einspeisepreis = immer der Strompreis |
| **Fester Einspeisepreis (pro kWh)** | feste Vergütung pro eingespeister kWh; gilt, wenn es keinen Sensor gibt oder er nichts liefert; 0 = nicht eingestellt |
| **Sensor Solarüberschuss** | Solarüberschuss in kW (über 0,1 = Überschuss, und er gilt noch 15 Minuten); leer = nie ein Überschuss |
| **Entität Gaspreis** | der aktuelle Preis eines m³ Gas, zum Beispiel aus einem dynamischen Tarif; hat Vorrang vor dem festen Gaspreis, solange der Sensor eine Zahl liefert |
| **Fester Gaspreis (pro m³)** | fester Preis pro m³ Gas, alles inklusive; gilt, wenn es keinen Sensor gibt oder er nichts liefert; ohne beides wird der Sensor nicht angelegt |
| **Brennwert des Gases (kWh pro m³)** | Wärme pro m³ Gas; standardmäßig 9,77 |
| **Wirkungsgrad des Kessels (0 bis 1,2)** | wie viel dieser Wärme die Heizkörper erreicht; standardmäßig 0,9 |
| **COP-Kurve der Klimageräte** | Punkte `Außentemperatur:COP`, durch Kommas getrennt, zum Beispiel `-5:2.8, 7:3.8, 15:4.5`; leer = der Sensor wird nicht angelegt |
| **Nach Kosten schalten** | an = die günstigste Quelle wählt, ob Gas oder das Klimagerät heizt, in jeder Zone mit einer Gas- und einer elektrischen Quelle; aus = nur zusehen |
| **Saisonsperre** | an = im Sommer wählt der Director zum Heizen immer die Klimaanlage, Gas bleibt Rückfall; aus = Kosten und Kältegrenze entscheiden das ganze Jahr |
| **Kältegrenze** | unterhalb dieser Außentemperatur heizt immer Gas; leer = keine Kältegrenze; standardmäßig 2 °C |
| **Spielraum vor dem Umschalten (%)** | um wie viel Prozent die andere Quelle günstiger sein muss, bevor umgeschaltet wird; standardmäßig 10 |

### Niederschlag setzt die Außengrenze außer Kraft

Die Außengrenze pro Zone ist eine Sparregel mit einer Annahme darunter: Ist es
draußen angenehmer als drinnen, öffnest du besser ein Fenster, als die
Klimaanlage einzuschalten. Fällt Niederschlag, bleibt das Fenster zu, also
passiert nichts, während es drinnen zu warm oder zu kalt bleibt.

Richte deshalb eine **Niederschlagsquelle** ein. Solange sie Niederschlag
meldet, überspringt Climate Director die **Außengrenze pro Zone** — genau wie
eine Vorbereitungs-Anforderung. Die Totzone, die Jahreszeit und die Außengrenze **pro
Quelle** gelten weiter; die wählen immer noch das Gerät. Die Nachlaufzeit
sorgt dafür, dass ein Fünf-Minuten-Schauer die Regelung nicht ins Schwingen
bringt. Ohne Quelle macht die Niederschlagsregel nicht mit.

Ein Raum ohne Fenster hat nichts davon. Dort schaltest du in der Zone
**Niederschlag hebt die 'Fenster-öffnen'-Regel nicht auf** ein, und die
Außengrenze gilt auch bei Niederschlag weiter.

### Heizsystem: zentral oder pro Zone

| Wahl | Was sie bedeutet | So füllst du sie aus |
|---|---|---|
| **Zentral** | Eine Wärmequelle für das ganze Haus. Einschalten für einen Raum wärmt den Rest mit. Denk an ein einziges smartes Thermostat, mit oder ohne Heizkörperregler. | Setze **dasselbe** Thermostat als Quelle unter jede Zone |
| **Pro Zone** | Jeder Teil des Hauses kann seine Wärme separat bekommen, über ein Zonenventil oder eine eigene Wärmequelle. | Gib jeder Zone ihr **eigenes** Ventil oder Gerät als Quelle; gibt es einen gemeinsamen Kessel, trage ihn als gemeinsame Wärmequelle ein |

Smarte Heizkörperregler allein sind keine Zonierung: Das Haus hat dann immer
noch einen Kreis und eine Wärmequelle, die für alle gleichzeitig an- oder
ausgeht. Wähle dann **Zentral**. Ein Kessel mit drei Zonenventilen ist
hingegen **Pro Zone**.

Diese Einstellung ändert nichts daran, wer laufen darf. Diese hält fest, was
deine Installation ist, damit die Konfigurationsprüfung warnen kann, wenn dein
Aufbau nicht dazu passt.

## Schritt 4 — Zonen

Eine Zone ist ein Raum. Pro Zone stellst du ein:

| Einstellung | Was sie tut |
|---|---|
| **Name** | das Label, das überall erscheint |
| **Innentemperatursensor** | worauf die Totzone rechnet; eine `climate.*`, die selbst misst, geht auch |
| **Vorrang an einem gemeinsamen Außengerät** | wie stark diese Zone ein gemeinsames Außengerät beansprucht; **niedriger gewinnt**. An einem Kreis darf keine Nummer doppelt vorkommen |
| **Was entscheidet, ob diese Zone läuft** | *der Haushalt* (Zeitplan, Schlaf, jemand zu Hause) oder *der Raum selbst* (nur der Anwesenheitssensor) |
| **Anwesenheitssensor dieser Zone** | welcher Sensor meldet, dass der Raum belegt ist |
| **Zustand, der belegt bedeutet** | der Zustand, den dieser Sensor als belegt meldet |
| **Noch so lange als belegt zählen (Sekunden)** | wie lange der Raum nach der letzten Meldung noch als belegt zählt; das fängt flackernde Melder auf |
| **Niederschlag hebt die 'Fenster-öffnen'-Regel nicht auf** | an für einen Raum ohne Fenster; dort gilt die Außengrenze auch bei Niederschlag weiter |
| **Folgt der Kostenregelung** | aus = diese Zone macht nichts mit den Kosten, die Außenfenster ihrer Quellen entscheiden; standardmäßig an |
| **Eigene Kältegrenze** | unter dieser Außentemperatur heizt in dieser Zone immer Gas; leer = die Kältegrenze der Energie-Einstellungen |
| **Diese Zone darf heizen** | aus = dieser Raum wird nie geheizt |
| **Zieltemperatur Heizen** | der Sollwert, den das Gerät beim Heizen bekommt — nicht der Startpunkt |
| **Heizen beginnen bei** | Heizen beginnt bei dieser Innentemperatur oder darunter |
| **Totzone Heizen** | wie weit über dem Startpunkt das Heizen stoppt |
| **Nur heizen unter dieser Außentemperatur** | darüber bleibt Heizen aus; leer = keine Grenze |
| **Diese Zone darf kühlen** | aus = dieser Raum wird nie gekühlt |
| **Zieltemperatur Kühlen** | der Sollwert, den das Gerät beim Kühlen bekommt |
| **Kühlen beginnen bei** | Kühlen beginnt bei dieser Innentemperatur oder darüber |
| **Totzone Kühlen** | wie weit unter dem Startpunkt das Kühlen stoppt |
| **Nur kühlen über dieser Außentemperatur** | darunter bleibt Kühlen aus; leer = keine Grenze |
| **Nur im Sommer kühlen** | koppelt Kühlen an die Jahreszeit aus den allgemeinen Einstellungen |

### So funktioniert die Totzone

Ein- und Ausschalten geschehen bei zwei verschiedenen Temperaturen, damit ein
Gerät nicht auf ein Zehntelgrad flattert:

- Heizen startet bei `innen ≤ Startpunkt` und stoppt bei `innen ≥ Startpunkt + Totzone`;
- Kühlen startet bei `innen ≥ Startpunkt` und stoppt bei `innen ≤ Startpunkt − Totzone`.

Der Startpunkt gilt als erreicht, der Stopppunkt als überschritten. Ein Grad
Totzone ist ein vernünftiger Anfang.

Stoppt eine Aufgabe, weil der Raum seine Temperatur hat, dann sagt die Meldung von
**Was entschieden wurde** genau das. Hält eine Außengrenze eine Aufgabe zurück,
dann nennt die Meldung diese Aufgabe: *es ist draußen zu warm zum Heizen* bei
**Nur heizen unter dieser Außentemperatur**, und *es ist draußen zu kalt zum
Kühlen* bei **Nur kühlen über dieser Außentemperatur**.

### Was der Bildschirm verweigert

Vier Dinge werden beim Speichern abgelehnt, weil sie eine Zone ergeben, die
zwar da ist, aber nie etwas tut:

- ein **leerer Name** — der Name legt die interne ID einer neuen Zone fest;
- eine **Zieltemperatur auf der falschen Seite des Startpunkts** — das Gerät
  bekommt dann eine Temperatur, für die es nichts tun muss;
- **Bänder, die sich berühren oder überlappen**: Der Stopppunkt des Heizens
  liegt auf oder über dem Startpunkt des Kühlens, oder der Stopppunkt des
  Kühlens auf oder unter dem Startpunkt des Heizens — der Raum würde dann
  abwechselnd heizen und kühlen;
- die Zone auf **den Raum selbst ohne Anwesenheitssensor**, oder eine Zone, die
  **weder heizen noch kühlen darf**.

### Haushalt oder der Raum selbst

- **Der Haushalt** (Standard): Zeitplan, Schlaf und Jemand-zu-Hause zählen.
  Setzt du zusätzlich einen Anwesenheitssensor, gilt der als Extra-Bedingung:
  Der Haushalt muss es erlauben **und** der Raum muss belegt sein.
- **Der Raum selbst**: Zeitplan, Schlaf und Jemand-zu-Hause werden
  übersprungen. Nur der Anwesenheitssensor entscheidet. Das erfordert also
  einen Anwesenheitssensor, sonst kann die Zone nie laufen.

So kann ein Raum nach Zeitplan laufen und ein anderer nach Anwesenheit.

## Schritt 5 — Quellen

Eine Quelle ist ein Gerät, das die Zone bedienen kann. Nachdem du eine Zone
gespeichert hast, wählst du sofort ihre Quellen.

| Einstellung | Was sie tut |
|---|---|
| **Name** | ein eigener Name für diese Quelle; leer = die Auswahl nennt das Gerät selbst |
| **Climate-Entität** | das Gerät selbst |
| **Was dieses Gerät kann** | nur heizen, nur kühlen oder beides. Ein Kessel ist *nur heizen* |
| **Energiequelle dieses Geräts** | Gas oder elektrisch, für den Kostenvergleich; leer = das Außenfenster entscheidet wie immer |
| **Dieses Gerät automatisch einschalten** | aus lässt es in Ruhe, siehe unten |
| **Reihenfolge innerhalb dieser Zone** | welche Quelle bevorzugt wird; **niedriger gewinnt** |
| **Verwenden ab dieser Außentemperatur** | die Untergrenze; gehört zum Fenster |
| **Verwenden bis zu dieser Außentemperatur** | die Obergrenze; gehört nicht zum Fenster |
| **Zonen, die dieses Gerät mitversorgt** | die Räume, die es mitheizt oder mitkühlt, sobald es läuft; leer = nur diese Zone |
| **So lange warten, bevor übernommen wird (Minuten)** | wie lange eine Quelle in diesem Gebiet schon nicht erreichbar sein muss; standardmäßig fünf Minuten, null ist sofort |

### Außengrenzen: halboffen

Die Untergrenze gehört zum Fenster, die Obergrenze nicht. Zwei benachbarte
Quellen decken so die ganze Skala ab, ohne Lücke und ohne Überlappung.

Willst du Gas unter 3 °C und die Klimaanlage darüber, setze die Grenze dann
**nicht** auf 3,0:

| Grenze | 2,9 °C | 3,0 °C | 3,1 °C |
|---|---|---|---|
| beide auf `3.0` | Gas | **Klimaanlage** | Klimaanlage |
| beide auf `3.1` | Gas | **Gas** | Klimaanlage |

Setze die Grenze bei **jeder** Quelle gleich und nie unterschiedlich — sonst
entsteht eine Überlappung, in der beide erlaubt sind.

### Wenn eine Quelle ausfällt: das Gebiet wird übernommen

Fülle **Zonen, die dieses Gerät mitversorgt** für ein Gerät aus, das mehr als
einen Raum wärmt oder kühlt — ein Kessel mit Heizkörpern im ganzen Haus ist der
gewöhnliche Fall. Leer lassen bedeutet *nur diese Zone*, und genau das geschah
vor dieser Einstellung; eine Installation, die das Feld leer lässt, merkt hier
also nichts.

Steht das Gebiet dort, passiert Folgendes, sobald eine Quelle darin nicht mehr
erreichbar ist:

- **dieses Gerät übernimmt die Aufgabe**, und das Außenfenster hält es nicht
  davon ab. Die Trennung Gas/Klimagerät bleibt bestehen, ist aber kein Grund
  mehr, ein Haus kalt stehen zu lassen;
- **nichts anderes in diesem Gebiet heizt oder kühlt noch**, solange dieses
  Gerät läuft. Die Geräte, die dadurch stillstehen, melden
  `shared_source_took_over`. Auch ein Gerät, das du selbst eingeschaltet hast,
  geht aus — hier steht es der Physik im Weg und nicht einem Außengerät;
- **kein Raum im Gebiet rückt auf seine nächste Quelle vor.** Sonst heizt ein
  Elektroofen in einem Raum, den der Kessel bereits wärmt.

Der Raum, dessen Quelle ausfiel, meldet weiter, was wirklich los ist: der Melder
*auf Reserve* geht an, und der Grund nennt das nicht erreichbare Gerät. So
bleibt ein kaputter Thermostat sichtbar, statt übertüncht zu werden.

**So lange warten, bevor übernommen wird** zählt ab dem Moment, in dem das Gerät
ausfiel, damit eine flackernde Integration den Brenner nicht alle paar Minuten
zündet. Fünf Minuten sind die Vorgabe, null übernimmt sofort — und ein nicht
lesbarer Moment, etwa direkt nach einem Neustart, ebenfalls.

Ein Gerät, bei dem **Dieses Gerät automatisch einschalten** aus ist, zählt hier
nicht als Auslöser: der Director hätte es nie selbst gestartet, also geht
nichts verloren, wenn es nicht mehr erreichbar ist, und niemand übernimmt
etwas. Eine von Hand bediente Schlafzimmer-Klimaanlage, deren Stecker gezogen
wird, stellt das ganze Haus also nicht auf Gas um.

### Ein Gerät, das du selbst einschaltest

Schalte **Dieses Gerät automatisch einschalten** aus für ein Gerät, das du von Hand
bedienst (zum Beispiel eine Klimaanlage in einem Schlafzimmer ohne
Anwesenheitssensor). Der Director:

- **schaltet es nie ein**, egal wie kalt oder warm dieser Raum wird;
- **lässt es so**, wie du es stellst;
- **schaltet es nur aus**, wenn es eine Aufgabe fährt, die das gemeinsame
  Außengerät nicht zulässt.

Kann eine Aufgabe nur von so einem Gerät erledigt werden, meldet die
Integration das einmal unter *Reparaturen*. Bestätigst du den Hinweis, bleibt
er weg — auch nach einem Neustart. Kommt später eine neue handbediente Aufgabe
in der Zone dazu, folgt ein neuer Hinweis.

## Schritt 6 — Klimakreise

Nur nötig, wenn Innengeräte sich ein Außengerät teilen. Hat jedes Gerät sein
eigenes Außengerät, lass das leer.

| Einstellung | Was sie tut |
|---|---|
| **Name** | ein Label, um Kreise auseinanderzuhalten |
| **Innengeräte** | welche `climate.*`-Entitäten an diesem Außengerät hängen. Nimm auch Geräte auf, die der Director nicht verwaltet: sie beanspruchen den Verdichter ebenfalls |
| **Kann gleichzeitig heizen und kühlen** | aus für ein gewöhnliches Multi-Split; an für ein Single-Split oder Drei-Leiter-VRF mit Wärmerückgewinnung |
| **Konfliktregel** | wer gewinnt, wenn zwei Räume gegensätzliche Aufgaben wollen |
| **Eine unterlegene Zone darf Luft umwälzen** | an = die unterlegene Zone geht auf `fan_only` statt auf aus, aber nur wenn das Gerät diesen Modus kennt; sonst geht es aus |
| **Pause beim Aufgabenwechsel (Sekunden)** | wie lange alles aus ist vor dem Umschalten |
| **Mindestlaufzeit vor einem Aufgabenwechsel (Sekunden)** | wie lange eine Aufgabe gelaufen sein muss, bevor die andere übernehmen darf |
| **Ruhezeit, bevor ein Gerät neu starten darf (Sekunden)** | verzögert nur Starten, nie Stoppen; Standard 180 Sekunden |
| **Höchstzahl gleichzeitig laufender Geräte** | die Kapazitätsgrenze des Außengeräts; leer = keine Grenze |

### Konfliktregeln

| Regel | Verhalten |
|---|---|
| **Priorität** (Standard) | die Zone mit der niedrigsten Prioritätsnummer gewinnt |
| **Wer zuerst kam** | die bereits laufende Aufgabe behält den Kreis; eine neue Anforderung wartet |
| **Bedarf** | die größte Abweichung vom Sollwert gewinnt |
| **Jahreszeit** | die Jahreszeit bestimmt die Aufgabe; alles in die andere Richtung tritt ab |

### Der Vorrang, vom Kreis aus

Speicherst du einen Kreis, landest du auf **Prioritäten auf diesem
Kreis**: die Zonen an diesem Außengerät, in der Reihenfolge, in der sie
derzeit gewinnen, mit ihrer Nummer dahinter. Wähle eine aus, um ihren Vorrang
zu ändern. Das Feld heißt **Vorrang in diesem Kreis**.

Das ist **dasselbe Feld** wie *Vorrang an einem gemeinsamen Außengerät* auf dem
Zonenbildschirm — zwei Wege hinein, eine Einstellung, die beiden können sich
also nie widersprechen. Hier siehst du nur sofort, wer gegen wen steht. Zwei
Zonen auf einem Kreis dürfen nicht dieselbe Nummer haben; der Bildschirm
lehnt das ab.

## Schritt 7 — Gemeinsame Wärmequellen

Ein Kessel oder eine Wärmepumpe, an dem/der mehrere Räume über ihre eigenen
Ventile hängen. Lass das leer, wenn das System seinen eigenen Brenner startet,
sobald ein Ventil darum bittet.

| Einstellung | Was sie tut |
|---|---|
| **Name** | ein Label, um Wärmequellen auseinanderzuhalten |
| **Climate-Entität** | der Kessel oder die Wärmepumpe selbst; darf nicht auch Quelle einer Zone sein, sonst bekäme er zwei Befehle |
| **Zonen, die er versorgt** | leer = alle Räume |
| **Feste Zieltemperatur** | leer = er folgt dem wärmsten Ziel der fragenden Räume |

Die Wärmequelle läuft, solange ein Raum, den sie bedient, geheizt wird, und
stoppt, sobald keiner mehr übrig ist.

## Schritt 8 — Exklusive Gruppen

Sollen zwei Geräte **nie** gleichzeitig laufen — ein Gaskessel und eine
Wärmepumpe, zum Beispiel? Verlass dich dafür nicht auf die Außengrenzen allein.
Ein zurückgebliebener Wert genügt, um beide gemeinsam anspringen zu lassen.
Setze sie stattdessen in eine exklusive Gruppe: Von den Geräten einer Gruppe
läuft immer nur eines. Das Feld **Geräte in dieser Gruppe** listet sie auf.

Bedenke, was eine Gruppe bedeutet: **ein** Gerät aus der Gruppe zur Zeit. Soll
der Gaskessel keiner Klimaanlage im Weg stehen, während zwei Klimaanlagen am
selben Kreis durchaus gemeinsam kühlen dürfen, dann mach eine Gruppe pro
Paar — Gas mit der einen, Gas mit der anderen.

Eine Gruppe betrifft das **Gerät**, nicht den Raum. Hängt derselbe Kessel
unter drei Räumen, musst du ihn nur einmal ankreuzen - woher du ihn auch wählst,
er zählt überall. Und zwei Räume, die denselben Kessel anfordern, stehen sich
nicht im Weg: das ist ein Gerät, das läuft.

Eine Gruppe bindet auch Geräte, die du selbst einschaltest: Kommt ein anderes
Mitglied der Gruppe an die Reihe, geht das handbediente Gerät aus. Und
umgekehrt: Läuft so ein Gerät schon, belegt es die Gruppe, und ein anderes
Mitglied wartet.

## Schritt 9 — Ruhefenster

Stunden, in denen der Director **von sich aus nichts beginnt**. Wer um elf Uhr
abends heimkommt und gleich ins Bett geht, muss das Haus nicht hochheizen
lassen.

Es ist eine Bremse fürs **Starten**, nicht fürs Weitermachen:

- was bereits läuft, bleibt geregelt;
- schaltest du selbst etwas ein, wird das aufgegriffen;
- wer schon zu Hause war, als das Fenster begann, wird nicht gebremst: er
  hält das Haus in Gang, auch mit einem Gerät, das aus war. Wer in ein leeres Haus
  nach dem Beginn heimkommt, bleibt still, bis das Fenster vorbei ist.

Fenster dürfen über Mitternacht laufen und kennen Wochentage. Ein Haushalt, der
werktags um neun ins Bett geht und am Wochenende um elf, setzt zwei:

| Ruhe ab | Ruhe bis | Tage, an denen das gilt |
|---|---|---|
| 21:00 | 09:00 | Mo Di Mi Do So |
| 23:00 | 09:00 | Fr Sa |

Setzt du keine Fenster, greift die Bremse nicht.

Jedes Fenster hat außerdem ein Häkchen **Dies ist ein Urlaubsfenster**. So ein
Fenster gilt nur bei eingeschaltetem Urlaubsplan und ersetzt dann die
gewöhnlichen; seine Wochentage zählen nicht mit. Setzt du gar keines, zählt ein
Urlaubstag als Samstag.

## Schritt 10 — Bewohner

Lass das leer für ein Gebäude, in dem niemand verfolgt wird; die
Anwesenheitstore werden dann übersprungen, statt alles dauerhaft zu blockieren.

| Einstellung | Was sie tut |
|---|---|
| **Name** | ein Label, um Bewohner auseinanderzuhalten |
| **Anwesenheitssensor** | meist eine `person.*`; sagt, ob dieser Bewohner zu Hause ist |
| **Schlafsensor** | wann dieser Bewohner schläft; leer = Schlaf wird nicht verfolgt |
| **Zustand, der schlafend bedeutet** | der Zustand, den der Schlafsensor beim Schlafen meldet |
| **Schlafsensor zählt ab** | ab wann dieser Sensor etwas bedeutet; leer = rund um die Uhr |
| **Schlafsensor zählt bis** | bis wann dieser Sensor etwas bedeutet; beide leer = rund um die Uhr |
| **Tage des Schlaffensters** | an welchen Tagen dieses Fenster gilt; leer = jeden Tag |
| **Ausschlafen bis** | bis wann der Schlafsensor morgens noch zählt; leer = das Schlaffenster ist die ganze Geschichte |
| **Morgen, an denen du ausschläfst** | die Morgen selbst, nicht die Abende davor; leer = jeden Tag |
| **Auch an Urlaubstagen ausschlafen** | ein = gilt an jedem Tag, den dein Urlaubskalender markiert |
| **Auf diese schlafende Person warten bis** | bis wann diese Person das Haus im Schlaf aufhält; leer = sie hält niemanden auf |
| **Tage, an denen gewartet wird** | an welchen Tagen diese Uhrzeit gilt; leer = jeden Tag |
| **Auch an Urlaubstagen auf diese Person warten** | aus = die Tage oben gelten wörtlich; ein = die Uhrzeit gilt an jedem Urlaubstag |
| **Aufstehen startet das Haus erst ab** | vor dieser Uhrzeit zählt diese Person nicht als wach, und Aufstehen startet das Haus nicht; nie an einem Urlaubstag; leer = Aufstehen startet es immer |
| **Tage, an denen Aufstehen das Haus nicht startet** | an welchen Tagen diese Uhrzeit gilt; leer = jeden Tag |

### Ausschlafen, und warum das nicht einfach ein längeres Schlaffenster ist

Das Schlaffenster erledigt zwei Aufgaben zugleich: Es sagt, wann „Telefon am
Ladegerät“ bedeutet, dass jemand im Bett liegt, und schaltet damit abends das
Haus aus, sobald alle Anwesenden zu Bett gegangen sind.

Dehnst du dieses Fenster bis ein Uhr mittags, zählt das Ladegerät auch an einem
gewöhnlichen Mittwoch als Schlaf: Wer um zehn nach Hause kommt oder von zu Hause
arbeitet, bekommt ein kaltes Haus. Kürzt du das Fenster auf das Wochenende, so
schaltet werktags nachts nichts mehr das Haus aus, und es heizt weiter, bis
jemand geht.

Deshalb steht das Ausschlafen für sich. Das Schlaffenster bleibt die Nacht - bei
den meisten etwa 21:00-08:00, jeden Tag. *Ausschlafen bis* dehnt nur den Morgen,
an den Morgen, die du ankreuzt. Achte auf den Unterschied: Ein Schlaffenster
läuft über Mitternacht und hängt daher am Tag seines Beginns, das Ausschlafen
dagegen am Morgen selbst. Ausschlafen am Samstag ist also Samstag.

Mit dem Häkchen **Auch an Urlaubstagen ausschlafen** gilt es an jedem Tag, den dein
Urlaubskalender markiert. Du trägst *Urlaub* in den Kalender ein, und das
Ausschlafen folgt von selbst.

Ausschlafen und die *späteste Aufstehzeit* leisten Verschiedenes und ergänzen
einander: Das Ausschlafen sagt, wie lange dem Schlafsensor geglaubt wird, die
späteste Zeit, wie lange das Haus auf eine schlafende Person wartet. Schlaft ihr
beide weiter, bleibt das Haus aus, bis die erste Person wirklich aufsteht - die
späteste Zeit tut dann nichts, denn es gibt niemanden, auf den zu warten wäre.

### Nach Hause kommen ist kein Schlafen

Der Schlafsensor kennt das Aufstehen, nicht das Nachhausekommen. Kommst du
herein, während dein Telefon noch am Ladegerät im Auto hängt, ist diese Meldung
älter als deine Ankunft und sagt nichts über jetzt. Die Integration zählt eine
Schlafmeldung deshalb nur, wenn sie nach der Ankunft liegt: Wer hereinkommt, ist
wach, bis er sein Telefon zu Hause wieder auf das Ladegerät legt.

### Auf den letzten Schläfer warten

Ohne Uhrzeit beginnt das Haus, sobald der erste Bewohner auf ist. Mit einer
Uhrzeit wartet das Haus: Ist jemand auf, während diese Person zu Hause noch
schläft, passiert nichts. Nach der eingetragenen Uhrzeit entfällt das Warten,
und das Haus richtet sich nach denen, die auf sind.

Zwei Bewohner, die beide 11:00 für Samstag und Sonntag eintragen, bekommen also:
Einer ist um 10:00 auf und nichts passiert; wacht der andere um 10:30 auf,
beginnt es um 10:30; schläft er weiter, beginnt es um 11:00. Es wirkt in beide
Richtungen - wer von beiden ausschläft, spielt keine Rolle.

Das Warten gehört zum Morgen, nicht zum Abend davor. Es beginnt erst, wenn alle,
die zu Hause sind, im Bett waren: Geht einer um elf schlafen, während der andere
noch auf ist, läuft das Haus für den, der auf ist, einfach weiter, auch nach
Mitternacht. Ist dieser Moment unbekannt, etwa nach einem Neustart, während
jemand auf war, wartet das Haus an diesem Morgen auf niemanden. **Auf diese
schlafende Person warten bis** tut das von selbst; es gibt nichts zusätzlich
einzustellen.

Wer zu Hause keinen Schlafsensor hat, schläft nie, und ein Haus mit so jemandem geht
nie schlafen: es wartet morgens auf niemanden, und die Bremse **Aufstehen startet das
Haus erst ab** bewirkt dann nichts.

Das steht getrennt vom Zeitplan. Ein Zeitplan sagt auch, wann das Haus wieder
*aus* soll; diese Uhrzeit sagt nur, wann man nicht länger auf jemanden warten
muss. Schlafen alle Anwesenden, bleibt das Haus aus - das ist das Schlaftor,
nicht diese Uhrzeit, und das Haus beginnt somit erst, wenn der Erste wirklich
aufsteht.

**Ein Urlaubstag zählt hier nicht von selbst als Samstag**, anders als bei den
Zeitplänen. Der freie Tag des einen ist der Arbeitstag des anderen: Zählten die
Schulferien als Samstag, hielte der Langschläfer das Haus auf, während der
andere zu Hause arbeitet. Die Tage bedeuten hier also wörtlich, was dort steht.
Soll auch an einem freien Wochentag auf dich gewartet werden, setz das Häkchen
*Auch an Urlaubstagen auf diese Person warten*; dann gilt die Uhrzeit an jedem
Urlaubstag, unabhängig vom Wochentag. Ein Urlaubstag, der auf einen Samstag fällt,
bleibt in jedem Fall ein Samstag.

Achte auf das Schlaffenster: Liegt die Uhrzeit außerhalb, gilt diese Person
ohnehin nicht mehr als schlafend und hält niemanden auf. Lass das
Schlaffenster also über die Uhrzeit hinaus laufen.

### Früh aufstehen, ohne das Haus zu starten

Wer an einem Arbeitstag um Viertel vor sechs aufsteht und um halb sieben aus dem
Haus geht, muss das Haus nicht starten. Trage bei dieser Person **Aufstehen
startet das Haus erst ab** ein, zum Beispiel 07:00, und bei **Tage, an denen
Aufstehen das Haus nicht startet** Montag bis Freitag. Steht sie früher auf, zählt
sie noch nicht als wach. Ist sonst niemand auf, bleibt das Haus aus, mit dem Grund
*wer früh aufsteht, startet das Haus noch nicht*. Steht jemand anderes ohne diese
Bremse auf, beginnt das Haus ganz normal.

Das ist eine Bremse für das **Beginnen**, genau wie das Ruhefenster: Läuft eine
Zone schon, läuft sie weiter. An einem Urlaubstag gilt die Bremse nie; ein Häkchen
dafür gibt es also nicht. Wer abends noch spät auf ist, steht nicht auf, solange
diese Person ein Schlaffenster hat: Die Bremse gilt dann nur nach einer Nacht, in der
alle, die zu Hause waren, im Bett waren. Ohne Schlaffenster zählt der Schlafsensor
rund um die Uhr, und dann wird an ihren Tagen auch gebremst, wer nach Mitternacht noch
auf ist. In den Stunden des Gästemodus gilt die Bremse ebenfalls nicht, und eine
Vorbereitungs-Anforderung lässt das Haus immer starten.

### Von Hand starten

Schaltest du selbst ein Gerät ein, während seine Zone noch auf den letzten
Schläfer, auf die Aufsteh-Bremse oder auf das Ruhefenster wartet, übernimmt der
Director diesen Raum: Er regelt ihn nach Innen- und Außentemperatur, mit Aus und
wieder An, bis das Warten von selbst vorbei ist. Das geht am Gerät selbst und mit
der Taste *Von Hand starten* pro Zone.

Nur diese drei Bremsen treten zur Seite. Hauptschalter, offene Fenster,
Außengrenzen, Jahreszeit, Kurzzyklusschutz und Kreise gelten weiter. Ein
gemeinsamer Kessel startet jede Zone, die er bedient; ein Gerät mit *Dieses Gerät
automatisch einschalten* aus zählt nicht, weil der Director das Einschalten dort
nie regelt. In einer Zone, die auf nichts wartet, tut die Taste nichts. Der
Handstart erlischt auch beim Schlafen, bei leerem Haus oder am nächsten Tag.
Fällt der Schlaf- oder Anwesenheitssensor kurz aus, bleibt der Handstart bestehen, bis wieder
eine Messung vorliegt; in der ersten lesbaren Runde gilt wieder die gewöhnliche
Regel. Fällt der Urlaubskalender aus, bleibt der Handstart ebenfalls bestehen, bis
wieder eine Messung vorliegt; der Kalender zählt nur, wenn *Wort, das Urlaub kennzeichnet* ausgefüllt ist. Die
Entscheidung nennt die Zone im Attribut `hand_starts`.

### Zeitpläne

Nachdem du einen Bewohner gespeichert hast, legst du seine Zeitpläne an:

| Einstellung | Was sie tut |
|---|---|
| **Dies ist ein Urlaubsfenster** | gilt nur während des Urlaubsplans und ersetzt dann die normalen Fenster |
| **Von** | der Beginn des Fensters; darf über Mitternacht laufen |
| **Bis** | das Ende des Fensters |
| **Tage** | leer = jeden Tag |

Ein Bewohner ohne Zeitplan nimmt nicht am Zeitplantor teil. Wer an einem Tag
kein Fenster hat, hält das Haus an diesem Tag nicht auf.

### Schlafsensor: kein Sensor, aber eine Taste?

Eine Taste (`button` oder `input_button`) kann nicht sagen, ob du schläfst —
ihr Zustand ist der Zeitpunkt des letzten Drucks. Was funktioniert, ist ein
`input_boolean`, den du mit einer Taste umschaltest: Lege den Schalter an,
wähle ihn als Schlafsensor mit `on` als Schlafzustand und lass eine Taste ihn
umschalten. Wer einen echten Schlafsensor hat (einen Bettsensor, ein kabelloses
Ladegerät), nutzt den: Das ist genauer.

Lässt du den Schlafsensor leer, zählt dieser Bewohner nie als schlafend.

## Schritt 11 — Türen und Fenster

Eine Öffnung, die lange genug offen steht, legt die betroffenen Zonen still.

| Einstellung | Was sie tut |
|---|---|
| **Name** | ein Label, um Öffnungen auseinanderzuhalten |
| **Sensor** | der Tür-, Fenster- oder Dachfensterkontakt; ein `binary_sensor.*`, `cover.*` oder `sensor.*` |
| **Zustand, der „offen“ bedeutet** | bei einem Fensterkontakt meist `on`, bei einem Dachfenster oder Rollladen `open`; Standard `on` |
| **Betroffene Zonen** | leer = die ganze Installation |
| **Verzögerung vor dem Aussetzen (Sekunden)** | leer oder 0 = sofort beim Öffnen |

Wählst du `open` als Offen-Zustand, zählen auch `opening` und `closing` als
offen: Ein Rollladen unterwegs ist nicht zu.

**Ein geteiltes Gerät folgt der Anforderung, nicht der Stille.** Steht derselbe
Kessel als Quelle unter mehreren Zonen, hält er nicht an, sobald eine dieser
Zonen stillgelegt wird: Fordert eine andere Zone in diesem Moment Wärme an,
gewinnt diese Anforderung und der Kessel läuft weiter. Ein geschlossenes System
kann nun einmal nicht den einen Raum heizen und den anderen nicht.

Dafür gibt es auf der Listenansicht der Öffnungen ein zweites Feld:

| Feld | Bedeutung |
| --- | --- |
| **Geräte, die bei jeder Öffnung stillstehen** | leer = alles bleibt pro Zone geregelt |

Was du dort ankreuzt, steht still, sobald irgendeine Öffnung der Anlage offen
steht, wo auch immer und mit ihrer eigenen Verzögerung — während alles Übrige
weiter pro Zone geregelt wird. Genau für den Kessel gedacht: diese Öffnung mit
**allen** Zonen zu verknüpfen legt auch die Klimageräte in jenen Räumen still,
das ganze Jahr über, obwohl die pro Raum gehören. Lässt du es leer, ändert sich
nichts am heutigen Verhalten deiner Anlage.

Der Raum nennt dann `opening_open_elsewhere` als Grund, sodass du siehst, warum
nichts geschieht. Zwei Dinge bleiben wie immer: Eine Zone mit Übersteuerung und
eine handbediente Quelle werden nicht gesteuert, auch von dieser Liste nicht.

Jede Öffnung hat eine eigene, unsichtbar gespeicherte ID, und daran hängt der
Überbrückungsschalter. Er bleibt bestehen, wenn du den Sensor ersetzt; der
**Name** ist nur das Etikett, das du selbst siehst. Hatte eine Öffnung noch
keine ID, dann ist diese ID der Sensor und heißt der Schalter nach dem Namen,
den der Sensor selbst anzeigt — erscheint er erst später oder benennst du ihn
um, folgt der Schaltername ohne Neuladen.

Der Schalter heißt `switch.*_uberbruckung_<opening>`. An = der Director tut so,
als gäbe es diese Öffnung nicht: ihre eigenen Zonen und der hausweite Stopp
ignorieren sie beide. Es gibt keine Laufzeit, der Schalter bleibt an, bis du
ihn selbst ausschaltest. Steht er an, während die Öffnung wirklich offensteht,
meldet der Director das unter *Reparaturen*.

## Schritt 12 — Speichern und schließen

Wähle im Hauptmenü **✅ Speichern und schließen**. Erst dann wird die
Installation weggeschrieben.

Ist etwas strukturell falsch — eine Zone ohne brauchbare Quelle, zwei Quellen
auf derselben Entität, ein Außenfenster, das nichts zulässt — landest du auf dem
Bildschirm **Etwas fällt auf**. Dort bietet das Feld **Was nun** zwei
Möglichkeiten. *Diese Änderungen behalten und zurück* schreibt die Installation
trotzdem weg und geht zum Hauptmenü zurück; *← Verwerfen und zurück* lässt deine
Änderung fallen und bringt dich zurück, um sie anzupassen.

Es ist eine **Warnung, keine Weigerung**: Eine Installation darf mit Absicht
ungewöhnlich sein, und nur du weißt, ob das so ist. Dieselbe Liste steht,
solange sie gilt, auch unter **Reparaturen**.

## Was du in Home Assistant bekommst

Ein Gerät pro Installation, darunter:

| Entität | Wofür |
|---|---|
| `sensor.*_letzte_entscheidung` | wie viele Zonen bedient werden, mit dem vollständigen Plan als Attributen |
| `sensor.*_wurde_<entity>_ansteuern` | der Modus, in den der Director dieses Gerät setzen würde — ein Sensor pro Gerät |
| `sensor.*_abweichungen` | wie viele Geräte gerade anders stehen als der Plan will; 0 = Director und Haus sind einig |
| `sensor.*_gunstigste_warmequelle` | welche Quelle eine kWh Wärme jetzt am günstigsten liefert (Gas oder Strom), mit beiden Kosten als Attribut; nur vorhanden, wenn Gaspreis, Strompreis und COP-Kurve eingestellt sind. Nur beobachten: nichts wird danach gesteuert |
| `sensor.*_umschalttemperatur_gas_und_klimagerat` | die Außentemperatur, unter der Gas bei den heutigen Preisen günstiger ist als das Klimagerät (das Attribut `verdict` sagt: Umschaltpunkt, überall elektrisch oder überall Gas); nur vorhanden, wenn Gaspreis, Strompreis und COP-Kurve gesetzt sind. Nur zusehen |
| `sensor.*_heizstunden_gas` | ein Zähler der Stunden, in denen Gas geheizt hat (Gas: der Kessel; elektrisch: eine Klimaanlage); nur vorhanden, wenn Gaspreis, Strompreis und COP-Kurve gesetzt sind; er steigt nur, daher speichert Home Assistant ihn stündlich als Statistik, zu nutzen neben Gaszähler und Klimaanlagenverbrauch, um die COP-Kurve zu berechnen. Nur Anzeige |
| `sensor.*_heizstunden_elektrisch` | ein Zähler der Stunden, in denen elektrisch geheizt hat (Gas: der Kessel; elektrisch: eine Klimaanlage); nur vorhanden, wenn Gaspreis, Strompreis und COP-Kurve gesetzt sind; er steigt nur, daher speichert Home Assistant ihn stündlich als Statistik, zu nutzen neben Gaszähler und Klimaanlagenverbrauch, um die COP-Kurve zu berechnen. Nur Anzeige |
| `sensor.*_quelle_<zone>` | welche Quelle diese Zone bedient, mit dem, was die Zone wollte, bekam und warum |
| `binary_sensor.*_<zone>_blockiert` | an, wenn eine Zone weniger bekam als verlangt oder laufen wollte, aber ein Umstand sie zurückhielt; die geschlossenen Tore stehen in den Attributen |
| `binary_sensor.*_<zone>_auf_ersatzgerat` | an, wenn eine Zone auf einem Ersatzgerät läuft, weil die erste Wahl unerreichbar ist |
| `binary_sensor.*_festgefahren` | an, wenn eine Zone zu lange auf demselben Wartegrund sitzt |
| `switch.*_director` | der Hauptschalter; aus = es wird nichts geregelt |
| `switch.*_urlaubsplan` | lässt jeden Tag als Samstag zählen, oder als eigenen Urlaubsplan |
| `switch.*_gastemodus` | regelt weiter, während die Bewohner weg sind |
| `switch.*_ubersteuerung_<zone>` | übergibt eine Zone vollständig an dich |
| `sensor.*_ubersteuerung_<zone>_endet` | wann die Übersteuerung dieser Zone endet; eine Timer-Karte zählt darauf zu |
| `switch.*_uberbruckung_<opening>` | an = diese Öffnung zählt nirgends mehr; nicht für ihre eigenen Zonen und nicht für den hausweiten Stopp |
| `number.*_prioritat_<zone>` | der Vorrang dieser Zone; auch aus einer Automatisierung setzbar |
| `number.*_vorbereitungsdauer` | wie lange eine Vorbereitung nach einem Tastendruck dauert |
| `number.*_komfort_heizen` | bis zu welcher Temperatur diese Zone heizt; Einschaltpunkt und Sollwert folgen |
| `number.*_komfort_kuhlen` | bis zu welcher Temperatur diese Zone kühlt; Einschaltpunkt und Sollwert folgen |
| `number.*_totzone_heizen` | wie weit der Raum sinken darf, bevor das Heizen wieder beginnt (unter *Konfiguration*) |
| `number.*_totzone_kuhlen` | wie weit der Raum steigen darf, bevor das Kühlen wieder beginnt (unter *Konfiguration*) |
| `number.*_verschiebung_heizen` | Grad, die zur Komforttemperatur beim Heizen jeder Zone gleichzeitig addiert werden; +2 bei Besuch |
| `number.*_verschiebung_kuhlen` | Grad, die zur Komforttemperatur beim Kühlen jeder Zone gleichzeitig addiert werden |
| `number.*_zurucksetzen_nach_std` | nach so vielen Stunden fällt alles hier Gewünschte auf das Menü zurück; 0 = nie |
| `switch.*_zurucksetzen_bei_schlaf` | lässt alles hier Gewünschte verfallen, sobald das Haus schlafen geht |
| `switch.*_zurucksetzen_bei_abwesenheit` | lässt alles hier Gewünschte verfallen, sobald alle weg sind |
| `button.*_jetzt_zurucksetzen` | setzt alle Komforttemperaturen auf einmal auf das zurück, was das Menü sagt |
| `button.*_<zone>_vorbereiten` | heizt oder kühlt diese Zone vor |
| `button.*_<zone>_von_hand_starten` | startet diese Zone von Hand durch das Warten auf einen Schläfer, die Aufsteh-Bremse oder das Ruhefenster |
| `select.*_jahreszeit` | stellt die Jahreszeit von Hand auf Automatisch, Sommer oder Winter; die Wahl überlebt einen Neustart |

Die Zonen-Entitäten hängen am Gerät der Zone (zum Beispiel *Dachboden*), die hausweiten am Gerät der
Installation. Oben stehen die ID-Muster; die Entitäts-ID folgt dem Namen, bei einer Zone steht also der
Zonenname davor (zum Beispiel `number.dachboden_komfort_kuhlen`). Bestehende Installationen behalten ihre alten
Entitäts-IDs.

Die Namen dieser Entitäten werden übersetzt, und Home Assistant leitet die
Entitäts-ID vom Namen ab. Steht dein Home Assistant in einer anderen Sprache,
heißen sie dort anders; suche dann nach dem Namen, wie er in der Oberfläche
steht.

Außerdem gibt es einen herunterladbaren Diagnose-Export mit der Konfiguration,
dem zuletzt gelesenen Schnappschuss und dem letzten Plan.

Der Director entscheidet bei **jeder Zustandsänderung** neu, die für ihn zählt —
eine Temperatur, ein Fenster, Anwesenheit, eine Übersteuerung — und zusätzlich
auf der **Uhr**: eine feste Neubewertung als Sicherheitsnetz, und genau zu den
Zeitpunkten, die er selbst in der Zukunft erwartet (das Ende einer Verzögerung,
einer Ruhezeit oder einer Anforderung). So bleibt eine Zone, in der sich nichts
ändert, in Ruhe, und greift trotzdem ein, sobald eine Zeitgrenze abläuft.

## Die Schalter und Tasten

- **Hauptschalter** (`switch.*_director`): aus = der Director tut gar nichts.
  Er lässt alles los und sendet nichts mehr — auch kein Aus. Was in dem Moment
  läuft, läuft also einfach weiter; willst du alles aus, schalte es selbst aus.
- **Gästemodus** (`switch.*_gastemodus`): Jemand Unverfolgtes wohnt da, also
  sagt „Haus leer“ nichts. Innerhalb des Fensters des Gästemodus hebt der
  Gästemodus auch das Ruhefenster auf. Schlaf der Anwesenden gilt weiter, und
  außerhalb dieses Fensters übernehmen die normalen Tore.
- **Urlaubsplan** (`switch.*_urlaubsplan`): Jeder Tag zählt als Samstag
  oder als eigenes Urlaubsfenster. Schaltet sich auch von selbst ein, sobald ein
  eingerichteter Kalender ein laufendes Ereignis mit dem Stichwort hat. Ohne
  Stichwort werden die Kalender ignoriert.
- **Übersteuerung** (`switch.*_ubersteuerung_<zone>`): übergibt eine Zone vollständig an
  dich. Der Director sendet dieser Zone nichts mehr — auch kein Aus. Die
  Kreisregeln gelten für die anderen Räume weiter. Er bleibt stehen, bis du
  ihn selbst wieder ausschaltest, auch über die Nacht und über ein leeres Haus
  hinweg: Es ist eine Entscheidung, die du zurücknimmst, nicht die von heute
  Abend. Damit lässt sich eine Zone tagelang eigenen Automationen überlassen.
  Ein Gerät, das du am Gerät *selbst* ausschaltest, erlischt sehr wohl zur
  Schlafenszeit oder bei leerem Haus; das steht weiter unten.
- **Überbrückung** (`switch.*_uberbruckung_<opening>`): an = diese Öffnung
  existiert für den Director nicht. Der Schalter bleibt an, bis du ihn selbst
  ausschaltest; steht er an, während die Öffnung wirklich offensteht, meldet der
  Director das unter *Reparaturen*.
- **Taste „Vorbereiten“** (`button.*_<zone>_vorbereiten`) und **Dauer**
  (`number.*_vorbereitungsdauer`): siehe unten.
- **Von Hand starten** (`button.*_<zone>_von_hand_starten`): startet diese Zone
  selbst, während das Haus noch wartet; siehe *Von Hand starten* in Schritt 10.

## Aktionen

| Aktion | Wofür |
|---|---|
| `climate_director.evaluate` | sofort neu entscheiden, ohne auf eine Zustandsänderung zu warten |
| `climate_director.precondition` | Vorbereiten oder Vorkühlen starten |
| `climate_director.cancel_precondition` | eine laufende Vorbereitungs-Anforderung abbrechen |
| `climate_director.set_override` | eine Zone für eine Laufzeit übergeben, ihr Gerät setzen und bei Ablauf die Wahl ausführen (`turn_off` / `leave`) |
| `climate_director.clear_override` | eine Zonen-Übersteuerung so beenden, wie der Schalter es tut: still |

`climate_director.evaluate` ist praktisch beim Einrichten. Im Schattenmodus
führt er weiterhin nichts aus — er rechnet nur neu.

## Die Komforttemperatur einstellen

Die Einstellungen einer Zone kennen pro Aufgabe drei Zahlen: den Sollwert, den Einschaltpunkt und die Totzone. Einzeln
im Menü ändern ist mühsam, wenn Besuch kommt, deshalb bietet der Director sie auch als Entitäten an, die du auf ein
Dashboard legst. Was du im Menü einstellst, bleibt die Vorgabe; was du hier verlangst, kommt obendrauf.

- **Pro Zone und Aufgabe**: `number.*_komfort_heizen` und `number.*_komfort_kuhlen`
  sind die Temperatur, bis zu der die Zone heizt oder kühlt. Einschaltpunkt und Sollwert folgen, sodass die Zahlen
  zueinander passen. `number.*_totzone_heizen` und `number.*_totzone_kuhlen` sagen, wie weit der
  Raum abweichen darf, bevor die Aufgabe neu beginnt.
- **Für das ganze Haus**: `number.*_verschiebung_heizen` und `number.*_verschiebung_kuhlen`
  addieren Grad bei jeder Zone gleichzeitig, zusätzlich zur Komforttemperatur dieser Zone.
- **Pro Zone**: Jede Zone hat außerdem eine eigene Verschiebung Heizen und Kühlen, die obendrauf kommt. Zusammen
  mit der des ganzen Hauses sind es höchstens ±5 °C: Haus +5 und Zone +5 ergibt +5, nicht +10.
- **Heizen und Kühlen bleiben getrennt**: verlangst du Heizen höher, als Kühlen beginnt, kappt der Director es knapp
  unter dem Kühlpunkt, mit mindestens einem halben Grad Abstand. Die Entität zeigt dann `capped_to_celsius` als
  Attribut, und das Log enthält eine Warnung. Eine Zone mit unbrauchbaren Werten fällt auf das Menü zurück.
- **Zurückfallen**: `number.*_zurucksetzen_nach_std` zählt ab der letzten Änderung, und
  0 bedeutet nie. `switch.*_zurucksetzen_bei_schlaf` und
  `switch.*_zurucksetzen_bei_abwesenheit` sind optional, und
  `button.*_jetzt_zurucksetzen` erledigt es von Hand. Ohne diese bleiben die Werte stehen, bis du sie
  selbst änderst; sie überstehen auch einen Neustart.

Ein Dashboard-Beispiel steht in [`docs/gewenste-temperatuur.md`](../gewenste-temperatuur.md).

## Vorbereiten und Vorkühlen

Die einzige Möglichkeit, ein leeres Haus laufen zu lassen, und mit Absicht die
einzige, die du von Hand einschalten musst.

- **Mit einer Taste**: Jede Zone hat `button.*_<zone>_vorbereiten`. Wie lange
  so ein Druck dauert, steht in `number.*_vorbereitungsdauer` (Standard
  60 Minuten, eine Viertelstunde bis zwei Stunden).
- **Mit der Aktion**:

  ```yaml
  action: climate_director.precondition
  data:
    zone_ids: [<zone>]
    minutes: 45
  ```

**Wichtig:** Du sagst nicht, was passieren soll. Die Anforderung öffnet nur die
Tür; danach entscheidet die Integration genau wie sonst — die Totzone prüft,
ob es zu kalt oder zu warm ist, die Jahreszeit und das Außenfenster pro Quelle
wählen das Gerät. Liegt der Raum bereits richtig, bleibt das Gerät aus.

Während einer Vorbereitungs-Anforderung gelten Hauptschalter, eine Übersteuerung, die
Totzone, die Jahreszeit, das Außenfenster pro Quelle, Fenster und Türen, der Kreis
und die exklusiven Gruppen weiter. Übersprungen werden: *jemand zu Hause*,
*wach*, *Zeitplan*, *Anwesenheit im Raum*, das Außenfenster pro Zone und das
Ruhefenster.

Ein offenes Fenster oder eine offene Tür **verweigert** eine Anforderung. Wer das
Fenster selbst geöffnet hat, darf sagen: Trotzdem starten.

```yaml
action: climate_director.precondition
data:
  zone_ids: [<zone>]
  minutes: 90
  ignore_openings: true
```

Eine Grenze, die du nicht vergessen kannst: **sie läuft von selbst ab.** Fragst
du länger als das eingestellte Maximum, wird deine Anforderung gekürzt. Keine Zeit
anzugeben gibt dir das Maximum; null oder weniger wird abgelehnt, denn das ist
keine Anforderung, sondern ein Tippfehler.

Eine Anforderung geht immer vor, zu jeder Stunde des Tages. Nur eine offene Tür
verlangt eine Bestätigung: ohne *Trotzdem tun* weist die Tür die Anforderung ab.

Abbrechen geht mit `climate_director.cancel_precondition`.

## Eine Übersteuerung mit Laufzeit

Der Übersteuerungsschalter oben gibt dir eine Zone zurück, bis du ihn selbst wieder
ausschaltest. Willst du eine Zone eine Stunde lang selbst setzen —
„Klimaanlage Schlafzimmer, eine Stunde auf 18 °C“ — dann ist das eine Aktion,
kein Script mit einem Timer daneben:

```yaml
action: climate_director.set_override
data:
  zone_id: schlafzimmer
  hvac_mode: cool
  temperature: 18
  minutes: 60
  when_done: turn_off
```

Die Aktion tut in derselben Entscheidungsrunde drei Dinge: Die Zone geht an dich
über (der Übersteuerungsschalter geht an), das Gerät bekommt den gewünschten
**Modus** und die **Temperatur**, und die **Laufzeit** wird gemerkt. Weil
Übergabe und Modus zusammen gehen, kann der Director deine Anforderung
zwischendurch nicht wieder ausschalten. Die Laufzeit übersteht einen Neustart.

| Feld | Bedeutung |
|---|---|
| **Zone** (`zone_id`) | die ID der Zone, wie in den Einstellungen |
| **Modus** (`hvac_mode`) | `heat`, `cool`, `fan_only` oder `off`; die Zone nimmt die Quelle mit dem meisten Vorrang, die diesen Modus liefern kann |
| **Temperatur** (`temperature`) | der Sollwert, in der Einheit deines Home Assistant; weglassen = nur der Modus |
| **Laufzeit** (`minutes`) | wie lange; weglassen = die Übersteuerung läuft nie von selbst ab, genau wie der Schalter |
| **Bei Ablauf** (`when_done`) | `turn_off` (Standard): das Gerät geht aus; `leave`: es bleibt, wie es steht |

Bei Ablauf schickt der Director genau einen Befehl gemäß *Bei Ablauf* und
entscheidet danach einfach wieder über die Zone. Schaltest du den
Übersteuerungsschalter zwischendurch von Hand aus oder rufst du
`climate_director.clear_override` auf, dann verfällt die Laufzeit still: Es geht
kein Befehl an das Gerät, der Director übernimmt die Zone wieder und schaltet
das Gerät nur aus, wenn seine eigene Entscheidung das verlangt. Eine Quelle mit
*Dieses Gerät automatisch einschalten* aus läuft also weiter, bis sie im Weg steht.

Das ersetzt eine Dashboard-Taste mit einem Timer-Script: eine Taste, ein Aufruf
von `set_override`. Zwei Dinge solltest du wissen: Hat die Zone keine Quelle,
die den gewünschten Modus liefern kann, schlägt der Aufruf mit einer Fehlermeldung
fehl, die Zone und Modus nennt; und im Schattenmodus geht zwar der Schalter um,
das Gerät aber nicht — dort wird nichts ausgeführt, auch das nicht.

Und eine **Temperatur**, die das Gerät nicht annimmt, wird auf die
nächstgelegene Grenze gebracht: Der Director lehnt nichts ab, er fragt nach
dem, was das Gerät annimmt.

## Eine Übersteuerung mit Laufzeit auf dem Dashboard

**Was du brauchst.** Die Beispiele unten nutzen die Custom Card **Simple Timer
Card** (<https://github.com/eyalgal/simple-timer-card>), die im Marketplace
steht: Einstellungen → Marketplace → nach „Simple Timer Card“ suchen →
Installieren → danach die Seite neu laden (älter als 2026.11: HACS → Frontend →
suchen → Herunterladen). Von Hand geht es auch: leg
`simple-timer-card.js` aus dem neuesten Release in `config/www` und füge
`/local/simple-timer-card.js` als Dashboard-Ressource vom Typ `module` hinzu. Die
Integration funktioniert auch ohne diese Karte — den Endzeit-Sensor gibt es so
oder so; die Karte ist nur fürs Dashboard.

`sensor.*_ubersteuerung_<zone>_endet` trägt den Moment, an dem die Übersteuerung
einer Zone endet. Mehr braucht eine Timer-Karte nicht: mit `mode: timestamp`
liest die Karte den Zustand als Endzeit, und `unknown` heißt, dass es nichts
herunterzuzählen gibt — keine Übersteuerung, eine Übersteuerung ohne Laufzeit oder eine,
die gerade abgelaufen ist. Das Attribut `start_time` trägt den Moment, an dem
die Übersteuerung gesetzt wurde; das ist die Voreinstellung von `start_time_attr`, und
die Karte nutzt es für ihren Fortschrittsring.

Das ist dieses Dashboard: zuerst eine Taste, die die Übersteuerung startet, darunter
die Karte mit der Abbrechen-Taste. Eine Taste, ein Aufruf — das ist die Taste,
die die alten Timer-Scripts ersetzt, und du machst eine pro gewünschter Dauer:

```yaml
type: vertical-stack
cards:
  - type: button
    name: Schlafzimmer 1 Stunde kühlen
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
      - entity: sensor.<device>_ubersteuerung_slaapkamer_endet
        mode: timestamp
        name: Schlafzimmer
        icon: mdi:timer
        buttons:
          - action:
              action: perform-action
              perform_action: climate_director.clear_override
            icon: mdi:close
            name: Abbrechen
            show_when: [running, finished]
    show_timer_presets: false
    show_active_header: false
    expire_action: remove
    visibility:
      - condition: state
        entity: sensor.<device>_ubersteuerung_slaapkamer_endet
        state_not: unknown
      - condition: state
        entity: sensor.<device>_ubersteuerung_slaapkamer_endet
        state_not: unavailable
```

Die Presets der Karte (`timer_presets`) funktionieren hier nicht: Die Karte kann
einen Timestamp-Sensor nicht selbst starten — das steht in der
Konfigurationsdokumentation der Karte — und deshalb steht die Start-Taste als
eigene Karte daneben.

Die Taste trägt keine `data`: `simple-timer-card` sendet den Sensor selbst als
Ziel mit, und `climate_director.clear_override` nimmt das an. Das ist der zweite
Weg, eine Zone zu benennen: neben **Zone** (`zone_id`) nehmen beide Aktionen
auch **Entität** (`entity_id`) an — den Übersteuerungsschalter
(`switch.*_ubersteuerung_<zone>`) oder den Endzeitsensor einer Zone. Eine
Automatisierung kann also auf das zeigen, was sie schon hat, ohne die Zone zu
nennen. Nur eine Übersteuerungs-Entität dieser Integration zählt; jede andere Entität
wird mit einer Meldung abgelehnt.

Eine Übersteuerung, die schon lief, bevor du diese Version installiert hast, hat keine
Startzeit in der Zustandsdatei: Der Sensor zeigt seine Endzeit weiterhin, und
nur der Fortschrittsring bleibt bis zum Ablauf am Anfang stehen.

## Selbst das Kommando übernehmen

- **Ein Gerät selbst ausschalten** (am Gerät oder auf der Fernbedienung) legt
  diese Zone still. Der Director schaltet es nicht zwei Sekunden später wieder
  ein. Die Zone macht wieder mit, sobald du sie selbst einschaltest, sobald
  jemand in ein leeres Haus zurückkommt, sobald alle Anwesenden ins Bett gehen
  oder sobald der nächste Tag ist (nach Mitternacht).
- **Ein Gerät für ein paar Stunden von Hand einschalten** machst du mit
  `climate_director.set_override` (siehe oben): Ein Aufruf übergibt die Zone
  und setzt das Gerät, und nach der Laufzeit räumt der Director selbst auf. Ein
  Script daneben, das das Gerät direkt setzt, geht nur, solange du diese Zone
  für die Dauer mit der Übersteuerung an dich zurückgibst; ohne Übersteuerung rechnet der
  Director bei der nächsten Auswertung seinen eigenen Plan durch und schaltet
  dein Gerät wieder aus. Ein Gerät mit *Dieses Gerät automatisch einschalten*
  aus braucht keine Übersteuerung.
- **Ein Raum, den du immer selbst bedienst**: Mach trotzdem eine Zone daraus
  (sonst kennt die Integration dieses Gerät nicht), wähle als
  Innentemperatursensor die `climate.*`-Entität des Geräts selbst und schalte
  bei der Quelle *Dieses Gerät automatisch einschalten* aus.

## Einen Schattenlauf beurteilen

Drei Sensoren machen einen Schattenlauf hinterher beurteilbar:

- **`sensor.*_abweichungen`** ist die Kennzahl. Null bedeutet, der Director ist
  einig mit dem, was gerade läuft. Eine kurze Spitze ist normal; ein Wert, der
  stehen bleibt, ist eine echte Meinungsverschiedenheit. Setze diesen Sensor in
  ein Verlaufsdiagramm.
- **`sensor.*_wurde_<entity>_ansteuern`** legst du neben den Verlauf der
  gleichnamigen `climate`-Entität. Zwei Linien, die einander folgen = der
  Director entschied dasselbe wie deine Automatisierungen.
- **`sensor.*_quelle_<zone>`** und **`binary_sensor.*_<zone>_blockiert`** sagen
  danach *warum*: welche Quelle gewählt wurde und welches Tor eine Zone
  zurückhielt.

## Blueprints und Meldungen

Climate Director versendet selbst keine Nachrichten. Wohin eine Meldung geht,
wie sie klingt und ob sie nachts kommen darf, ist von Haushalt zu Haushalt
verschieden. Stattdessen legt die Integration Ereignisse und Melder bereit, an
die du deine eigene Automatisierung hängst. Drei davon solltest du nicht
auslassen:

| Blueprint | Warum du ihn nicht missen kannst | Import-Link |
|---|---|---|
| **Überwachung** | meldet stilles Versagen: eine Zone, die festhängt, oder eine Zone, die auf einem teureren Ersatzgerät läuft | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/monitoring.yaml` |
| **Abgelehntes Vorbereiten** | du hast eine Taste gedrückt und nichts passierte; dieser meldet es, mit einer *Trotzdem starten*-Taste | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/precondition_refused.yaml` |
| **Was entschieden wurde** | das praktischste Werkzeug beim Einrichten und beim Schattenlauf | `https://github.com/Sarnog/ha-climate-director/blob/main/blueprints/automation/climate_director/decisions.yaml` |

Importieren geht über **Einstellungen → Automatisierungen und Szenen →
Blueprints → Blueprint importieren**, mit dem Link oben.

> **Nur Importieren reicht nicht.** Ein Blueprint ist eine Vorlage; es hört
> erst etwas zu, wenn du eine Automatisierung daraus baust. Tu das sofort nach
> dem Importieren.

Solange niemand auf eine abgelehnte Vorbereitungs-Anforderung hört, steht dazu ein
Reparaturhinweis in Home Assistant. Der verschwindet von selbst, sobald eine
Automatisierung auf diesem Ereignis steht.

Die Meldung von **Was entschieden wurde** spricht standardmäßig in normaler
Sprache: die Integration baut den Satz selbst, in der Sprache deiner
Oberfläche, mit dem Raum, dem, was passiert, dem Gerät unter dem Namen, den du
ihm gegeben hast, und dem Grund als gewöhnlichem Satz — zum Beispiel
*Wohnzimmer: wird heizen mit Heizkessel auf 23.0 °C — der Raum fragt danach.*
Das Feld *Bericht / Message* bleibt eine Vorlage: lässt du es in Ruhe, bekommst
du diesen Satz, und schreibst du deinen eigenen Text, dann bleibt der stehen.
Der Grund selbst bleibt in beiden Fällen ein stabiler Wert zum Filtern. Das
Event `climate_director_decision` trägt diese vier Felder fertig mit —
`reason_text`, `action_text`, `source_name` und `message` —, damit eine
Automatisierung ohne Vorlagen eine lesbare Meldung bauen kann; `reason` bleibt
das Filterwort und `reason_text` ist derselbe Grund als gewöhnlicher Satz.

Willst du nur hören, wenn sich wirklich etwas ändert, dann fülle im Blueprint
*Alleen deze acties / Only these actions* aus. Das Event trägt dafür das feste
Feld `action`, mit einem von fünf Werten: `heat` (*wird heizen*), `cool` (*wird
kühlen*), `off` (*geht aus*), `stays_off` (*bleibt aus*) oder `left_alone` (*wird
in Ruhe gelassen*). Wählst du nur `off`, bekommst du eine Meldung, sobald ein
Gerät ausgeht, mit dem Grund dazu, und nicht jedes Mal, wenn ein Raum aus bleibt.
Lässt du das Feld leer, bekommst du jede Aktion.

## Probleme lösen

- **`binary_sensor.*_festgefahren`** geht an, wenn eine Zone zu lange auf demselben
  Wartegrund sitzt (Standard 15 Minuten) — und nur dafür. Eine volle
  Außengerät zählt nicht mit: Das wird erst frei, wenn ein anderer Raum
  aufhört zu fragen, und das darf Stunden dauern. Dieser Raum gilt sehr wohl als
  blockiert. Im Attribut `unusable_entities` steht daneben, welche
  eingerichteten Entitäten nicht lesbar sind — vertippt, gelöscht oder
  vorübergehend `unavailable`, und ebenso ein Sensor, der lesbar ist, aber keine
  Zahl liefert (`no number`). Das schaltet den Melder nicht ein; dafür kommt
  nach fünf Minuten ein Reparaturhinweis.
- **`binary_sensor.*_<zone>_auf_ersatzgerat`** geht an, wenn eine Zone auf einer
  Quelle läuft, die nicht die erste Wahl war, weil die erste Wahl unerreichbar
  ist. Der Raum wird einfach warm — und genau deshalb merkst du ohne Melder
  nichts, bis die Energierechnung kommt.
- **Reparaturhinweise** unter *Reparaturen* zeigen strukturelle Fehler in der
  Konfiguration. Die Zonen, die stimmen, werden derweil normal geregelt; eine
  kaputte Zone legt die Installation nicht still.
- **Eine Entität, die fünf Minuten lang nicht lesbar ist**, steht ebenfalls
  dort, samt Liste. Das ist kein Fehler in der Konfiguration, sondern in der
  Wirklichkeit: ein Sensor mit leerer Batterie, ein Gerät ohne Netz oder eine
  umbenannte Entität. Die Wartezeit hält ein kurzes Stocken beim Neustart
  heraus. Besonders bei einer unlesbaren Raumtemperatur zählt das, denn dann
  lässt der Director ein laufendes Gerät in Ruhe und dieses Gerät hält sein
  Außengerät auf seiner Betriebsart fest.
- **Eine Rolle, die einen Modus verlangt, den das Gerät nicht fahren kann**,
  erscheint dort nach fünf Minuten ebenfalls. Etwa eine Quelle mit der Rolle
  *Heizen und Kühlen* an einem Gerät, das nur `heat` und `off` meldet: Der
  Director überspringt sie fürs Kühlen, und von außen sieht das aus wie ein
  Raum ohne Bedarf. Prüfe die Rolle unter *Konfigurieren* oder die `hvac_modes`
  des Geräts unter *Entwicklerwerkzeuge*.
- **Ein Gerät, das seinen Befehl nicht ausführt**, meldet sich nach etwa zehn
  Minuten. Der Director verlangt die ganze Zeit dasselbe und das Gerät meldet
  weiterhin etwas anderes: Der Aufruf wird angenommen und nichts passiert, oder
  das Gerät stellt sich sofort zurück. Prüfe, ob das Gerät erreichbar ist, ob es
  den Modus annimmt, und ob etwas anderes es zurückstellt — ein
  Thermostatzeitplan oder eine andere Automatisierung. Im Schattenmodus kommt
  diese Meldung nie: Dort wird absichtlich nichts ausgeführt.
- **Ein gespeicherter Zustand, der beiseitegelegt werden musste**, meldet sich
  ebenfalls unter *Reparaturen*. In der Speicherdatei stehen die laufenden
  Vorbereitungs-Anforderungen und die Geräte, die du von Hand ausgeschaltet hast. Ist sie
  unlesbar, wird sie umbenannt und der Director beginnt mit leerem Zustand:
  diese Anforderungen und Abschaltungen sind weg, der Rest deiner Anlage nicht.
  Willst du sie zurück, stelle die Datei aus einem Backup wieder her und lade
  die Integration neu.
- **Schlafeinstellungen ohne Schlafsensor** — ein Schlafensfenster, Ausschlafen oder eine Frist ohne
  Schlafsensor kann nie wirken; die Meldung nennt die toten Einstellungen. Füge einen Schlafsensor hinzu oder
  entferne diese Einstellungen.
- **Ein Fenster, das nie aufgeht** — Beginn und Ende fallen zusammen; die Meldung nennt das Fenster. Wähle eine
  andere Beginn- oder Endzeit.
- **Ein halb ausgefülltes Gästefenster** — nur ein Ende ist ausgefüllt, daher gilt der Gästemodus den ganzen
  Tag. Fülle beide Enden aus oder lasse das Fenster leer.
- **Ein Cover mit dem falschen Offen-Zustand** — ein Cover meldet `open`; bei jedem anderen Zustand zählt es nie
  als offen. Setze den Offen-Zustand auf `open`.
- **Eine Festschlagzeit unter der eingestellten Ruhe** — die Festschlagmeldung kommt, während ein Kreis oder
  eine Quelle ihre Ruhe nimmt. Setze die Festschlagzeit über die Ruhe oder senke die Ruhe.
- **Die Zeitplan-Sperre ohne Zeitplan an einem Wochentag** — an diesem Tag kann nichts starten; die Meldung
  nennt die Wochentage. Füge einen gewöhnlichen Zeitplan hinzu oder schalte die Zeitplan-Sperre aus.
- **Eine Quelle ohne automatisches Einschalten im Gebiet eines Kessels** — ist *Dieses Gerät automatisch einschalten*
  aus und liegt die Quelle in den *Zonen, die dieses Gerät mitversorgt* eines Kessels, ohne dass beide in einer
  exklusiven Gruppe stehen, hält nichts die Quelle zurück, solange der Kessel läuft; die Meldung nennt die Quelle
  und den Kessel. Nimm beide in eine exklusive Gruppe auf.
- **Ein Kessel unter mehr als einer Zone ohne Gebiet** — eine Quelle mit *Nur heizen*, die unter zwei oder mehr
  Zonen steht, während nirgends *Zonen, die dieses Gerät mitversorgt* ausgefüllt ist: ohne Gebiet hält nichts ein
  anderes Gerät davon ab, neben dem Kessel zu laufen. Die Meldung nennt das Gerät. Trag die Zonen ein, die der
  Kessel mitversorgt.
- **Die Diagnose** (bei der Integration herunterladbar) enthält die
  Konfiguration, den zuletzt gelesenen Schnappschuss und den letzten Plan. Mit
  diesen dreien ist jede Entscheidung exakt nachvollziehbar.

Unter **Reparaturen** kannst du diesen Meldungen begegnen, mit dem, was sie bedeuten und was du dagegen tust:

- **Climate Director: <count> Öffnung(en) von <name> sind überbrückt, während sie offenstehen**
  — du hast eine Öffnung überbrückt, während sie wirklich offensteht; schließe die
  Öffnung oder schalte die Überbrückung aus.
- **Climate Director: <count> Gerät(e) von <name> führen ihren Befehl nicht aus**
  — ein Gerät nimmt den Aufruf an, ändert sich aber nicht; prüfe, ob es
  erreichbar ist und ob etwas anderes es zurücksetzt.
- **Climate Director: <name> musste seinen gespeicherten Zustand beiseitelegen**
  — die Zustandsdatei war unlesbar und wurde umbenannt; Anforderungen und
  Handeingriffe von vor dem Neustart sind weg, stelle die Datei aus einer
  Sicherung wieder her, wenn du sie brauchst.
- **Climate Director: <name> hat ein Konfigurationsproblem** — die Installation
  ist strukturell falsch; die Zonen, die stimmen, werden weiter geregelt, also
  prüfe die Konfiguration.
- **Climate Director: <name> hat handbediente Aufgaben** — eine Zone hat nur
  Quellen, die nie von selbst starten; bei einer Quelle muss *Dieses Gerät
  automatisch einschalten* an sein, oder bestätige die Meldung.
- **Niemand hört eine abgelehnte Vorbereitungs-Anforderung** — keine
  Automatisierung hört auf das Ablehnungsereignis; importiere das Blueprint
  *Abgelehntes Vorbereiten* (`precondition_refused.yaml`) und baue daraus eine
  Automatisierung.
- **Climate Director: <name> stellt eine Jahreszeit ein, die <count> Aufgabe(n) aussperrt**
  — die Jahreszeit steht auf einer, in der eine eingestellte Aufgabe nie laufen
  darf; ändere die Jahreszeit oder die Aufgabe.
- **Climate Director: <name> kann <count> Entität(en) nicht lesen** — eine
  eingestellte Entität gibt es nicht, sie ist weg oder liefert keine Zahl;
  korrigiere die Entität oder bring den Sensor zurück.
- **Climate Director: <name> verlangt einen Modus, den <count> Gerät(e) nicht fahren können**
  — eine Rolle verlangt einen Modus, den das Gerät nicht meldet; ändere die
  Rolle oder wähle ein anderes Gerät.

## Bekannte Einschränkungen

- Den Schattenmodus gibt es, damit der Director auf deiner Anlage erst ein
  paar Wochen zusieht, bevor er etwas schalten darf. Beurteile jede Runde
  anhand des Schattenlaufs: Was in einem Haus bewiesen ist, ist es in deinem
  noch nicht.
- Ein Gerät **ohne Kreis** kann eine eigene Ruhezeit haben: das Feld
  **Ruhezeit, bevor dieses Gerät erneut starten darf (Sekunden)**
  (`min_cycle_time` pro Quelle). Die Ruhezeit füllt sich nicht von selbst: Trage
  sie bei jeder Quelle ohne Kreis von Hand ein.
- Ein Innensensor pro Zone: Die ganze Zone folgt dieser einen Messung.
- Trocknen ist keine eigene Aufgabe des Directors.
- Niederschlag zählt als Ja/Nein: Es gibt keinen Schwellenwert.

## Anwendungsfälle

Die Integration kennt drei Formen:

1. **Gas pro Zone.** Jede Zone hat ihren eigenen Kessel oder Gasheizer als
   Quelle.
2. **Ein Multi-Split.** Mehrere Zonen hängen am selben Klimakreis, mit einer
   Priorität pro Zone.
3. **Die Kombination.** Klimakreise für die Zimmer, eine gemeinsame Wärmequelle
   (etwa ein Kessel) für den Rest.

## Wörterliste der Oberfläche

Die Bildschirme und Schaltflächen verwenden die Wörter unten. Diese stehen
hier zusammen, weil der Text oben sie nicht überall wörtlich nennt.

| Wort | Bildschirm |
|---|---|
| Diesen Kreis löschen | Klimakreis |
| Diese Gruppe löschen | Exklusive Gruppe |
| Diese Wärmequelle löschen | Gemeinsame Wärmequelle |
| Diese Öffnung löschen | Öffnung |
| Dieses Fenster löschen | Ruhefenster |
| Diesen Bewohner löschen | Bewohner |
| Diese Quelle löschen | Quelle |
| Diesen Zeitplan löschen | Zeitplan |
| Diese Zone löschen | Zone |

## Sprachen

Die Erklärung unter jedem Eingabefeld folgt der Sprache deines Home Assistant.
Mitgeliefert: Niederländisch, Englisch, Deutsch, Französisch, Spanisch und
Arabisch.

[![Kauf mir einen Kaffee auf Ko-fi](https://img.shields.io/badge/Ko--fi-Kauf%20mir%20einen%20Kaffee-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/sarnog)
[![Sponsor via GitHub](https://img.shields.io/github/sponsors/sarnog?style=for-the-badge&logo=github&label=Sponsors&color=EA4AAA)](https://github.com/sponsors/sarnog)
