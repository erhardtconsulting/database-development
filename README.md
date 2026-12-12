# Database Development

Dieses Repository enthält die Materialien für **Database Development**, das Folgemodul zu **Relational Databases** an der HFTM.

## Ziel des Kurses

Der Kurs zeigt, wie relationale Datenbanken in professioneller Softwareentwicklung eingesetzt werden. Im Zentrum steht die Frage:

> Wie entwickle ich mit PostgreSQL, Spring Boot, Hibernate/JPA und Flyway eine robuste, wartbare und performante datenbankgestützte Anwendung?

Die konkrete Unterrichtstechnologie ist Spring Boot. Die behandelten Prinzipien bleiben aber bewusst übertragbar: Datenmodellierung, ORM, Migrationen, Transaktionen, Query Design, Performance und Tests.

## Starterprojekt

Ab Block 2 wird ein kleines Spring-Boot-4-Starterprojekt verwendet:

```text
../db-2-app
```

Das Projekt ist als eigenes Repository beziehungsweise Submodule neben `db-2` eingebunden. Nach der Wiederholung trägt es den ganzen zweiten Block: Die Studierenden klären zuerst, warum ein ORM in der Entwicklung hilft und warum JPA/Hibernate im Java-/Spring-Umfeld verwendet wird. Danach prüfen sie die Spring-Boot-Einrichtung über `pom.xml`, `application.yml`, Entity Mapping und Repositories. Im nächsten Schritt wird Flyway als Migrationswerkzeug im selben Projekt vertieft. Zum Abschluss lesen sie die High-Level-Architektur von `db-2-app` mit Controller, Service, Repository, Mapper, Entity und PostgreSQL.

Der rote Faden von Block 2 lautet:

```text
Warum ORM? -> Warum JPA/Hibernate? -> Warum Flyway-Migrationen? -> Wie arbeitet db-2-app?
```

Das Starterprojekt bleibt dabei bewusst unvollständig. Die Studierenden müssen zentrale Datenbanklogik wie Pflichtfelder, Constraints und Repository-Entscheide selbst entwickeln und begründen. Bereits gelaufene Flyway-Migrationen werden nicht nachträglich angepasst; Verbesserungen entstehen als neue Migrationen.

Ab Block 3 ergänzt `db-2-app` ein Checkpoint-System für Quereinstieg, Nacharbeit und Lösungseinsicht. Der normale Unterricht startet weiterhin beim Starter. Bei Bedarf erzeugt `./course-state create block-3-start ...` eine separate Arbeitskopie mit dem passenden Einstiegspunkt; `block-3-complete` enthält die sichtbare Lösung mit Transaktionsworkflow, Events und Optimistic Locking.

## Leitfallstudie

Alle Materialien arbeiten mit einem **Ticket-System für internen Support**. Die Fallstudie ist klein genug für Unterrichtslektionen und reich genug für typische Datenbankentwicklungsfragen:

- Benutzer, Teams und Zuständigkeiten
- Tickets mit Status, Priorität und Verantwortlichen
- Kommentare und Ereignisverlauf
- Labels und n:m-Beziehungen
- Reporting-Abfragen, Transaktionen, Migrationen und Performance-Fragen

## Struktur

- `docs/` - Lehrbuch im MyST/Jupyter-Book-Format
- `slides/` - Marp-Folien mit HFTM-Theme
- `planning/` - Unterrichtsplanung
- `exercises/` - Diagnose- und Übungsaufgaben
- `postgres/` - PostgreSQL-Container, Schema und Testdaten

## Voraussetzungen

- Python 3.12+
- Poetry
- Node.js 18+
- Docker oder Podman

## Lehrbuch bauen

```bash
poetry install
cd docs
jupyter book build --site
```

Mit aktivierter Poetry-Umgebung kannst du alternativ aus dem Projektroot bauen:

```bash
npm run docs:build
```

Hinweis: `jupyter book build .` funktioniert mit dem MyST-basierten Jupyter-Book-CLI nicht, weil `.` als Dateiargument interpretiert wird.

## Folien starten

```bash
npm install
npm run slides:serve
```

Die Folien werden standardmässig auf Port `5002` bereitgestellt.

## PostgreSQL-Fallstudie starten

```bash
cd postgres
docker compose up --build
```

Verbindungsdaten:

- Host: `localhost`
- Port: `5433`
- Datenbank: `ticket_system`
- Benutzer: `ticket_user`
- Passwort: `ticket_user`

Das Container-Image wird über GitHub Actions als `ghcr.io/erhardtconsulting/database-development:ticket-system-17.9` gebaut.

## Kurs und Datenbank ohne Veröffentlichung verifizieren

Die Verifikation verwendet ausschliesslich öffentliche Eingaben aus diesem Checkout. Sie benötigt weder das Lehrer-Repository noch Veröffentlichungs-Zugangsdaten. Voraussetzungen sind Python 3.15, Poetry 2.3.4, Node.js 22, Chrome oder Chromium, Poppler (`pdftotext`) sowie Docker mit Compose v2.24 oder neuer.

```bash
npm ci
poetry install --no-interaction --sync
python3 -m unittest discover -s tests -v
python3 scripts/verify.py all
```

Ein Chrome ausserhalb von `PATH` kann mit `CHROME_PATH=/pfad/zum/browser` angegeben werden. Einzelne Prüfungen laufen mit `python3 scripts/verify.py myst`, `marp`, `pandoc` oder `postgres`.

Der Ablauf prüft die MyST-Seite, alle Marp-PDFs, eine Übung mit Pandoc/Eisvogel und das Ticket-System. PostgreSQL startet dabei mit einem eigenen Compose-Projekt, flüchtigem Datenverzeichnis und ohne Host-Port immer aus dem frischen synthetischen Fixture. Danach laufen die diagnostischen Abfragen und Assertions unter anderem für sechs Tickets. Das Compose-Projekt wird auch nach einem Fehler aufgeräumt.

Jede Prüfung meldet Name, vollständige Kandidatenrevision, Ergebnis und Exit-Code. Fehlerdiagnosen werden bereinigt. Die Nachweise liegen nur lokal unter `.verification/<revision>/`; Build-Ausgaben liegen unter `docs/_build/` und `slides/_build/`. Diese Pfade sind von Git ausgeschlossen.

Der read-only GitHub-Check heisst **Verify course / course-and-postgres**. Für eine spätere Administrator-Kontrolle sind insbesondere diese Befunde reproduzierbar:

```bash
git rev-parse HEAD
python3 -m unittest discover -s tests -v
python3 scripts/verify.py postgres
```

## Lizenz

Dieses Werk steht unter der Creative Commons Attribution-ShareAlike 4.0 International License (CC-BY-SA 4.0).
