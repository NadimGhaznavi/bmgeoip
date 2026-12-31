---
title: Changelog
lang: en
locale: en-US
language_name: English
translation_key: bmgeoip-changelog
permalink: /CHANGELOG/
---

## [Unreleased]

## [1.6.1] - 2026-12-31 @ 15:46

### Summary

The sidebar now names Bear & Moose so readers know where the link leads.

### Changed

- Rename the sidebar link from “My Website” to “Bear & Moose” and keep its destination unchanged.

## [1.6.0] - 2026-12-25 @ 12:15

### Summary

The Bear & Moose documentation site now links directly to server setup,
browser lookups and the API. Contributors can track work across project
switches and record release tags with DevLog.

### Added

- Show how HTTP and ZeroMQ lookups reach MariaDB in a new API diagram.
- Pin the BMForge DevLog skill and link its workflow from the project instructions.

### Fixed

- Restore the lookup, CSV, development and coding guides and fix the broken server setup link.

## [1.5.1] - 2026-12-25 @ 11:23

### Summary

A transient TLS record error can now recover during the current refresh
without waiting for another host to claim the job.

### Fixed

- Restart only the affected HTTPS download once after a TLS record read
  failure. Discard partial bytes, keep certificate verification enabled
  and log the family, attempt, byte count and reason.
- Test recovery and failure after staging IPv4, including preservation of
  both published families and takeover after lease expiry. Document the
  recovery procedure for operators.

## [1.5.0] - 2026-12-25 @ 10:33

### Summary

BMGeoIP can serve lookups from K3s while two independently installed native
refreshers share a single Galera dataset. If the active host stops, the
other can finish the refresh without exposing partial data.

### Added

- Added a weekly active/passive refresh timer, expiring database lease,
  bounded imports and atomic publication of IPv4 and IPv6.
- Added a read-only HTTP and ZeroMQ image, database readiness checks,
  private K3s workload template and managed publication tooling.
- Pinned BMOps 0.3.4 guidance and declared the production database in bmops.json.
- Added a native refresh installer, upgrade and removal checks, an
  operator runbook and isolated three-member Galera acceptance tests.

### Changed

- Require PyMySQL 1.2 or newer and verify TLS 1.3 and database identity
  for cluster TCP connections. The standalone server retains its local schedule.

## [1.4.1] - 2026-10-28 @ 04:57

- Updated README.

## [1.4.0] - 2026-10-20 @ 19:08

This release is named for the element **Helium (He)**. Helium was detected in the Sun's spectrum before scientists discovered it on Earth.

- Use CMDB declarations as the source for listener defaults, persistent state and
  the default local database reference. Add validated production network overrides
  and a restart command; preserve settings during reinstall and upgrade.

## [1.3.1] - 2026-10-05 @ 18:21

- Updated `scripts/new-release.sh` script.

## [1.3.0] - 2026-10-05 @ 05:51

- Add CMDB scanner metadata: subtype `GeoIP Service`, supplier `Nadim-Daniel`,
  and codename `Insight`.

## [1.2.5] - 2026-10-04 @ 18:58

## [1.2.3] - 2026-10-04 @ 05:44

## [1.2.2] - 2026-10-03 @ 19:29

- Add a GitHub account link to the documentation's left author pane.

## [1.2.1] - 2026-10-03 @ 19:25

- Add a screenshot gallery covering the web interface and its main sections.
- Display CSV file update times in the browser's local timezone as `yyyy-mm-dd HH:MM`.

## [1.2.0] - 2026-10-03 @ 18:56

- Complete re-write of the website docs.
- Recover missing MariaDB credentials during upgrade: generate a private
  database.env, create the local BMGeoIP database/account if needed, reset the
  application password, and grant database access. Preserve existing credentials.

## [1.1.0] - 2026-10-03 @ 18:18

- Add the Rebuild Jekyll Site GitHub Pages workflow, based on AX3L's build and
  deployment workflow, with automatic builds on pushes to main and manual runs.

## [1.0.0] - 2026-10-03 @ 18:12

- Website homepage updates.

- Align storage and setup documentation with MariaDB, consolidate HTTP and ZMQ
  contracts in the API reference, and document all fourteen provider fields with
  a populated example. Clarify explicit legacy migration and installer limits.

- Main page rewrite.

- Move IP address lookup and ZeroMQ request documentation into separate guides,
  and name the ZeroMQ guide BMGeoIP ZMQ API.

- Split server setup and development into separate guides, linked from the
  documentation index.

- Add a modular ZMQ lookup worker on `tcp://0.0.0.0:54301`, using AX3L's
  versioned JSON envelope and the shared IPv4/IPv6 lookup interface. Report
  invalid requests and unavailable data, manage worker startup/shutdown with
  HTTP, and document the protocol and client timeouts.

## [0.4.1] - 2026-10-03 @ 11:11

- Fix IP lookup timeouts by indexing numeric range prefixes and matching packed
  endpoints in SQL. Migrate existing records at startup without downloading or
  reimporting unchanged CSVs; preserve all provider fields and overlapping matches.

## [0.4.0] - 2026-10-03 @ 11:00

- Add an IP Address Lookup form between CSV Data Files and Status Messages,
  with raw JSON in a nested Lookup Results box. Search local IPv4/IPv6 ranges,
  preserve all provider fields, and report invalid input and unavailable data.
- Rename the Dataset Progress panel to Dataset Status.

## [0.3.1] - 2026-10-03 @ 10:34

- Rename the Downloads navigation link and page title to GeoIP.
- Display CSV data file sizes in MB with two decimal places.
- Remove the redundant “Web interface running” text from the download page header.

## [0.3.0] - 2026-10-03 @ 10:17

- Add a CMDB-style Status Messages box with Timestamp, Source, and Message
  columns, live updates, and a shared bounded history covering startup,
  scheduled refreshes, dataset processing, schedule changes, and failures.

- Restore the theme's narrow left author sidebar on all documentation pages
  by applying the single layout and author profile defaults to pages.
- Download missing IPv4/IPv6 CSVs automatically at server startup, show live
  download/validation/import progress, and import validated records into SQLite
  after startup and scheduled downloads. Preserve previous records on failed
  imports and skip unchanged CSVs on restart.
- Add CMDB-style database mechanics and domain interfaces, DAL coding guidance,
  and an isolated `--state-dir` option for development.

## [0.2.0] - 2026-10-03 @ 09:10

- Add CMDB-style upgrade and uninstall scripts. Upgrades reuse installation and
  preserve state; uninstallation removes the service, application, CSVs, settings,
  logs, service account crontab, Linux account, and group.

## [0.1.2] - 2026-10-03 @ 08:30

- Capture and verify the expected schedule-save error log in server tests so
  simulated permission failures do not print an unexplained traceback.

## [0.1.0] - 2026-10-03 @ 08:22

- Fix release tooling to update BMGeoIP's version constant and use BMGeoIP
  names in help and error messages.

- Match the documentation and download interface to the logo with forest green
  backgrounds, cream text, and golden yellow and orange accents.

- Add a CMDB-style CSV download schedule page in dark blue and teal, with enabled
  and cron controls, persistent service-account cron scheduling, validated IPv4/IPv6
  downloads, and CSV paths, modification times, and sizes. Update installation
  permissions and document scheduling and download logs.

- Add a configurable GeoIP source interface for IPv4/IPv6 CSV retrieval from
  ipapi.is, with full validation, atomic file replacement, failure preservation,
  and retrieval tests and documentation.

- Add a CMDB-style systemd web server on port 54300 with Jinja2 templates,
  health endpoints, a dedicated service account, installation tooling, and server tests.

- Adapt coding guidelines to the GeoIP project and link them from the documentation index.

- Establish the Bear & Moose GeoIP project documentation site and logo.
- Use the project logo as the site favicon.
- Add a project version constant and changelog to prepare for release tooling.

---

[Documentation index]({{ '/' | relative_url }})
