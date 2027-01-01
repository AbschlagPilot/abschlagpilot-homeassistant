# Changelog

Alle wesentlichen Änderungen an der **AbschlagPilot für Home Assistant (HACS)** Integration werden in dieser Datei dokumentiert.

Das Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

---

## [v1.2.0] - 2026-12-29

### Neu
- **Diagnose-Sensoren pro Zähler (`Zähler: <Name>`):** Für jeden in AbschlagPilot hinterlegten Zähler wird nun eine eigene Diagnose-Entität (`EntityCategory.DIAGNOSTIC`) angelegt.
  - Zeigt den zuletzt gespeicherten Zählerstand (`latest_value`) in der jeweiligen Einheit.
  - Stellt detaillierte Metadaten als Attribute bereit: `meter_id`, `utility_type`, `purpose`, `obis_code`, `last_reading_date`, `last_reading_datetime`, `last_reading_source`, `days_since_last_reading` und `is_overdue`.

### Behoben & Verbessert (inkl. Fixes aus v1.1.1)
- **Stabileres API-Timeout- & Retry-Handling:** Request-Timeout von `15s` auf `30s` erhöht; `GET`-Anfragen wiederholen sich bei Timeout oder Verbindungsfehlern automatisch einmal nach `2s`.
- **Push-Button immer verfügbar:** Der Geräte-Button **„Zählerstände jetzt senden“** bleibt nun auch dann bedienbar (`available = True`), wenn der letzte geplante Polling-Abruf fehlgeschlagen ist.
- **Bessere Sichtbarkeit übersprungener Zählerstände:** Ungültige Quell-Sensoren sowie von AbschlagPilot übersprungene/abgelehnte Zählerstände werden jetzt als `WARNING` statt `DEBUG` geloggt.
- **Korrekte `state_class` für Verbrauchssensoren:** Jahresverbrauchs- und Solarertragssensoren nutzen nun `SensorStateClass.TOTAL` statt `MEASUREMENT` für volle Kompatibilität mit dem Home-Assistant-Energie-Dashboard und Langzeitstatistiken.
- **HACS-Manifest bereinigt:** Veralteter Schlüssel `render_readme` aus `hacs.json` entfernt.

*English summary: Added diagnostic per-meter sensors (`EntityCategory.DIAGNOSTIC`) exposing the latest reading value, timestamp, source, overdue flag, and OBIS metadata. Includes all `v1.1.1` stability fixes (30s timeout with GET retry, always-available push button, warning logs on skipped readings, `SensorStateClass.TOTAL` for consumption/solar sensors, and removed deprecated `render_readme` from `hacs.json`).*

---

## [v1.1.0] - 2026-12-28

### Neu
- **Bidirektionaler Zählerstands-Sync (Home Assistant ➔ AbschlagPilot)** direkt über die Home-Assistant-UI (*Einstellungen ➔ Geräte & Dienste ➔ AbschlagPilot ➔ Konfigurieren*):
  - **Täglicher Zeitplan:** Optionaler automatischer Push zu konfigurierbarer Uhrzeit (Standard: `23:55`).
  - **Sensor-Zuordnung per Dropdown:** Ordne AbschlagPilot-Zählern (Hauptstrom, Gas, Wasser, PV/BKW, Einspeisung `2.8.0`) bequem beliebige Home-Assistant-Sensoren zu.
  - **Sofort-Push:** Neuer Geräte-Button **„Zählerstände jetzt senden“** sowie Service-Aktion `abschlagpilot.push_readings`.
- **Übersetzungen & Service-Definitionen:** Vollständige deutsche und englische Übersetzungen (`strings.json`, `translations/de.json`, `translations/en.json`) sowie `services.yaml` ergänzt.

*English summary: Added bidirectional meter reading push from Home Assistant to AbschlagPilot via the UI Options Flow (optional daily schedule defaulting to `23:55`, sensor-to-meter mapping dropdowns, "Push readings now" device button, and `abschlagpilot.push_readings` service) with DE/EN translations.*

---

## [v1.0.1] - 2026-12-28

### Neu & Verbessert
- **Lokale Brand-Icons:** `brand/icon.png` und `brand/icon@2x.png` für eine saubere Darstellung in der Home-Assistant-UI hinzugefügt.
- **Dokumentation:** `README.md` bereinigt und klarer auf die native UI-Einrichtung ausgerichtet.

*English summary: Added local brand icons (`icon.png` and `icon@2x.png`) for Home Assistant UI display and cleaned up `README.md`.*

---

## [v1.0.0] - 2026-12-28

### Neu
- **Erstveröffentlichung der offiziellen AbschlagPilot HACS-Integration:**
  - **UI-Config-Flow:** Einrichtung per `ap_live_...` API-Key und automatischer Haushaltsauswahl (Multi-Property-Support).
  - **Stündliches Polling (`scan_interval: 3600s`):** Konfigurierbarer `DataUpdateCoordinator` (Minimum `300s`).
  - **Native Entitäten:** Gesamt-Cockpit (Gesamtsaldo, empfohlener/aktueller Abschlag, Differenz, Empfehlung), Sparten-Sensoren (Strom, Gas in kWh & m³, Wasser, Solar/BKW), Letzter Monat sowie Binary Sensor `Warnungen` (`problem`).
  - **CI-Validierung:** HACS- und Hassfest-Validierungs-Workflows eingerichtet.

*English summary: Initial release of the official AbschlagPilot HACS integration with UI Config Flow (API key + household selector), hourly polling coordinator, utility/cockpit/alert entities, and HACS/Hassfest CI validation.*

[v1.2.0]: https://github.com/AbschlagPilot/abschlagpilot-homeassistant/compare/v1.1.1...v1.2.0
[v1.1.0]: https://github.com/AbschlagPilot/abschlagpilot-homeassistant/compare/v1.0.1...v1.1.0
[v1.0.1]: https://github.com/AbschlagPilot/abschlagpilot-homeassistant/compare/v1.0.0...v1.0.1
[v1.0.0]: https://github.com/AbschlagPilot/abschlagpilot-homeassistant/releases/tag/v1.0.0
