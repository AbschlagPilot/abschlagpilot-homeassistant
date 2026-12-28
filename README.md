# AbschlagPilot für Home Assistant (HACS)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=AbschlagPilot&repository=abschlagpilot-homeassistant&category=integration)

Offizielle Home-Assistant-Integration für [AbschlagPilot](https://abschlagpilot.de) — bringe Gesamtsaldo, Abschlagsempfehlungen, Jahresverbräuche (Strom, Gas in kWh & m³, Wasser), Solar-Ersparnis und Vertrags-/Ablesewarnungen direkt per UI in dein Home-Assistant-Dashboard.

---

## Einrichtung in 3 Schritten

1. **In HACS installieren:**
   Klicke oben auf den Button **„Open HACS repository“** (oder füge `https://github.com/AbschlagPilot/abschlagpilot-homeassistant` in HACS unter *Benutzerdefinierte Repositories* als **Integration** hinzu), lade die Integration herunter und starte Home Assistant einmal neu.
2. **API-Key in AbschlagPilot erstellen:**
   Öffne [abschlagpilot.de/profil#smart-home](https://abschlagpilot.de/profil#smart-home) und erstelle einen persönlichen API-Schlüssel (`ap_live_...`).
3. **Integration in Home Assistant hinzufügen:**
   Gehe zu *Einstellungen ➔ Geräte & Dienste ➔ Integration hinzufügen ➔ **AbschlagPilot***, füge deinen API-Key ein und wähle (falls du mehrere Haushalte hast) deinen Haushalt im Dropdown aus.

---

## Bereitgestellte Entitäten

| Bereich | Entitäten | Hinweise |
| :--- | :--- | :--- |
| **Gesamt-Cockpit** | Gesamtsaldo (`EUR`), Empfohlener Abschlag (`EUR`), Aktueller Abschlag (`EUR`), Abschlagsdifferenz (`EUR`), Empfehlung (`INCREASE` / `REDUCE` / `OPTIMAL`) | Inklusive Detail-Attributen auf dem Gesamtsaldo |
| **Strom** *(falls aktiv)* | Strom Saldo (`EUR`), Strom Jahresverbrauch (`kWh`) | Nur erstellt, wenn ein aktiver Stromvertrag vorliegt |
| **Gas** *(falls aktiv)* | Gas Saldo (`EUR`), Gas Jahresverbrauch (`kWh`), Gas Jahresverbrauch (`m³`) | Inklusive Brennwert- & z-Zahl-Umrechnung |
| **Wasser** *(falls aktiv)* | Wasser Saldo (`EUR`), Wasser Jahresverbrauch (`m³`) | Nur erstellt, wenn ein aktiver Wasservertrag vorliegt |
| **Solar / BKW** *(falls aktiv)* | Solar Ersparnis (`EUR`), Solar Ertrag (`kWh`), Solar Autarkie (`%`) | Nur erstellt, wenn ein aktiver Solarzähler vorliegt |
| **Letzter Monat** | Letzter Monat Gesamtkosten (`EUR`) | Mit Verbrauchsaufschlüsselung in den Attributen |
| **Warnungen** | Binary Sensor `Warnungen` (`problem`) | Aktiv bei Kündigungs-/Preisgarantiefristen ($\le 60$ Tage) oder überfälligen Ablesungen ($> 28$ Tage) |

---

## Bidirektionaler Zählerstands-Sync (HA ➔ AbschlagPilot)

Du kannst deine Home-Assistant-Zählersensoren direkt in der Integrations-UI an AbschlagPilot zurücksenden (kein `rest_command` und kein Blueprint erforderlich):

1. Öffne *Einstellungen ➔ Geräte & Dienste ➔ AbschlagPilot ➔ **Konfigurieren***.
2. Aktiviere **„Täglichen Zählerstands-Sync an AbschlagPilot aktivieren“** und wähle die gewünschte Uhrzeit (Standard: `23:55`).
3. Ordne jedem deiner AbschlagPilot-Zähler (z. B. Hauptstrom, Gas, Wasser, Balkonkraftwerk, Einspeisung `2.8.0`) den passenden Home-Assistant-Sensor per Dropdown zu.
4. Über den neuen Geräte-Button **„Zählerstände jetzt senden“** oder die Aktion `abschlagpilot.push_readings` kannst du jederzeit einen sofortigen Sync auslösen.

---

## Datenschutz & Polling

- **Stündliches Polling (`scan_interval: 3600s`):** Standardmäßig fragt die Integration die Kennzahlen einmal pro Stunde ab (konfigurierbar über *Konfigurieren* auf der Integrationskarte, minimal `300s`).
- **Keine sensiblen Personendaten:** Der Endpunkt überträgt ausschließlich aggregierte Energie-, Vertrags- und Zählerkennzahlen — keine E-Mail-Adressen, Adressen, PLZ oder Vertragsnummern.

---

*English summary: Official HACS custom integration for [AbschlagPilot](https://abschlagpilot.de). Install via HACS, enter your `ap_live_...` API key in the Home Assistant UI Config Flow, select your household if you manage multiple properties, and get all utility balances, installment recommendations, consumption metrics, and contract/reading alerts as native sensors.*
