<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Werkzeuge, Fallstudien und Forschungsarbeiten zum Reverse Engineering von Websites, Spielen, Anwendungen, nativen Binärdateien, Firmware und Kommunikationsprotokollen.

[English](README.md) · [简体中文](README.zh-CN.md) · **Deutsch**

[Website durchsuchen](https://awesomerea.org/) · [Ressourcen](https://awesomerea.org/resources/) · [Fallstudien](https://awesomerea.org/cases/) · [Publikationen](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Anleitungen in weiteren Sprachen</summary>

[العربية](README.ar.md) · **Deutsch** · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Auf GitHub finden Sie den [englischen Katalog](README.md#resources), die [Fallstudien](docs/cases.md) und das [Literaturverzeichnis](docs/papers.md). Der [Repository-Index](docs/repositories/README.md) enthält noch ungeprüfte Projekte aus der automatischen Auswertung von README-Dateien.

Der Name eines Eintrags führt zur Originalquelle. Unter „Full entry“ finden Sie Voraussetzungen, Einschränkungen sowie die Quellen und das Datum der [Prüfung](https://awesomerea.org/about/).

## Nach Aufgabe suchen

- Eine Benutzeroberfläche untersuchen — [Websites](README.md#website) · [Anwendungen](README.md#app)
- Ein Spiel rekonstruieren und die erzeugte Binärdatei mit dem Original vergleichen — [Spiele](README.md#game) · [Fallstudien zu Spielen](https://awesomerea.org/cases/#cases-game)
- Kompilierten Code analysieren oder Symbole wiederherstellen — [Native Binärdateien](README.md#native-binary) · [Agenten und MCP](README.md#agents-and-mcp)
- Firmware und Gerätekommunikation untersuchen — [Firmware](README.md#firmware) · [Protokolle](README.md#protocol)
- Verfahren und Ergebnisse vergleichen — [Vergleichsstudien](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) prüft, wie gut KI-Agenten eine Website nach der Erkundung im Browser nachbauen können. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) bewertet die Ausführung alltäglicher Aufgaben im Browser.

## Daten nutzen

- Der [API-Index](https://awesomerea.org/api/v1/index.json) verweist auf JSON- und CSV-Dateien für Ressourcen, Publikationen, Kategorien und ungeprüfte Projekte.
- [catalog.json](https://awesomerea.org/catalog.json) enthält die ausgewählten Ressourcen. Über den [JSON Feed](https://awesomerea.org/feed.json) können Sie Ergänzungen und Änderungen verfolgen.
- [llms.txt](https://awesomerea.org/llms.txt) beschreibt die Seitenstruktur, [llms-full.txt](https://awesomerea.org/llms-full.txt) bündelt die Einträge in einer Markdown-Datei. Auf [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) stehen die Daten als Parquet und JSONL bereit.
- Das [Katalogformat](data/README.md) beschreibt die Felder, zulässigen Werte und Prüfkriterien.

## Mitwirken

Lesen Sie den [Leitfaden für Beiträge](CONTRIBUTING.md) und wählen Sie das passende Formular. Für die Arbeit mit Programmieragenten gibt es außerdem [AGENTS.md](AGENTS.md) und die [Anleitung für Pull Requests](docs/agent-contributing.md).

[Ressource vorschlagen](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Publikation empfehlen](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Übersetzung korrigieren](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Veralteten Eintrag melden](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Über die Sammlung

Namensgeber ist das eigenständige Projekt [REA](https://github.com/morluto/rea) (Reverse Engineer Anything) mit Kommandozeilenschnittstelle und MCP-Server. Die Kennzeichnung REA im Katalog bezieht sich auf dieses Projekt.

Die eigenen Texte und der Code der Sammlung stehen unter der [MIT-Lizenz](LICENSE). Für verlinkte Projekte gelten deren jeweilige Lizenzen.

Verwenden Sie zum Zitieren der Sammlung [CITATION.cff](CITATION.cff). Geben Sie bei Werkzeugen und Publikationen die Originalquelle an, bei automatisch ermittelten Zahlen zusätzlich die Commit-ID oder das Erhebungsdatum.

[Erhebungsmethode](docs/source-scan.md) · [Build-Status](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Nach oben](#readme)
