<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Hulpmiddelen, praktijkvoorbeelden en onderzoek naar reverse-engineering van websites, games, apps, native binaire bestanden, firmware en communicatieprotocollen.

[English](README.md) · [简体中文](README.zh-CN.md) · **Nederlands**

[Zoeken op de website](https://awesomerea.org/) · [Bronnen](https://awesomerea.org/resources/) · [Praktijkvoorbeelden](https://awesomerea.org/cases/) · [Artikelen](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Gidsen in andere talen</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · **Nederlands** · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Op GitHub vind je de [Engelstalige catalogus](README.md#resources), de [praktijkvoorbeelden](docs/cases.md) en de [literatuurlijst](docs/papers.md). De [repository-index](docs/repositories/README.md) bevat projecten die automatisch in README-bestanden zijn gevonden en nog op beoordeling wachten.

Klik op de naam van een bron om het origineel te bekijken. Onder ‘Full entry’ staan de vereisten, beperkingen, geraadpleegde bronnen en de datum van de [beoordeling](https://awesomerea.org/about/).

## Zoeken op taak

- Een gebruikersinterface onderzoeken — [Websites](README.md#website) · [Apps](README.md#app)
- Een game reconstrueren en het binaire bestand vergelijken met het origineel — [Games](README.md#game) · [Praktijkvoorbeelden](https://awesomerea.org/cases/#cases-game)
- Gecompileerde code analyseren of symbolen herstellen — [Binaire bestanden](README.md#native-binary) · [Agenten en MCP](README.md#agents-and-mcp)
- Firmware en communicatie van apparaten onderzoeken — [Firmware](README.md#firmware) · [Protocollen](README.md#protocol)
- Methoden en resultaten vergelijken — [Vergelijkende studies](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) meet of AI-agenten een website kunnen nabouwen door die in een browser te verkennen. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) meet hoe ze alledaagse taken in de browser uitvoeren.

## Gegevens gebruiken

- De [API-index](https://awesomerea.org/api/v1/index.json) verwijst naar JSON- en CSV-bestanden met bronnen, artikelen, categorieën en nog te beoordelen projecten.
- [catalog.json](https://awesomerea.org/catalog.json) bevat de geselecteerde bronnen. Volg toevoegingen en wijzigingen via de [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) geeft een overzicht van de website en [llms-full.txt](https://awesomerea.org/llms-full.txt) bundelt de vermeldingen in één Markdown-bestand. Op [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) staan de gegevens in Parquet en JSONL.
- Het [catalogusformaat](data/README.md) beschrijft de velden, toegestane waarden en beoordelingscriteria.

## Bijdragen

Lees de [handleiding voor bijdragen](CONTRIBUTING.md) en kies het juiste formulier. Gebruik je een programmeeragent, raadpleeg dan ook [AGENTS.md](AGENTS.md) en de [handleiding voor pull requests](docs/agent-contributing.md).

[Een bron voorstellen](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Een artikel aanbevelen](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Een vertaling verbeteren](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Verouderde informatie melden](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Over de collectie

De collectie is vernoemd naar [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), een zelfstandig project met een opdrachtregelinterface en een MCP-server. De aanduiding REA in de catalogus verwijst naar dat project.

De oorspronkelijke teksten en de code van de collectie vallen onder de [MIT-licentie](LICENSE). Elk vermeld project behoudt zijn eigen licentie.

Gebruik [CITATION.cff](CITATION.cff) om de collectie te citeren. Verwijs voor artikelen en hulpmiddelen naar de oorspronkelijke bron. Vermeld bij automatische tellingen de commit-ID of de datum van de momentopname.

[Verzamelmethode](docs/source-scan.md) · [Buildstatus](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Terug naar boven](#readme)
