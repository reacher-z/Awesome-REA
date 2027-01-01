<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Verktyg, fallstudier och forskningsartiklar om reverse engineering av webbplatser, spel, appar, binärfiler, fast programvara och kommunikationsprotokoll.

[English](README.md) · [简体中文](README.zh-CN.md) · **Svenska**

[Sök på webbplatsen](https://awesomerea.org/) · [Resurser](https://awesomerea.org/resources/) · [Fallstudier](https://awesomerea.org/cases/) · [Artiklar](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Guider på andra språk</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · **Svenska** · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

På GitHub hittar du [den engelska katalogen](README.md#resources), [fallstudierna](docs/cases.md) och [litteraturförteckningen](docs/papers.md). I [projektindexet](docs/repositories/README.md) listas projekt som hittats genom automatisk genomsökning av README-filer och som väntar på granskning.

Resursens namn leder till originalkällan. Länken ”Full entry” visar förutsättningar, begränsningar, källor och datum för [granskningen](https://awesomerea.org/about/).

## Hitta resurser efter uppgift

- Undersök ett användargränssnitt — [Webbplatser](README.md#website) · [Appar](README.md#app)
- Återskapa ett spel och jämför den byggda binärfilen med originalet — [Spel](README.md#game) · [Fallstudier om spel](https://awesomerea.org/cases/#cases-game)
- Analysera kompilerad kod eller återskapa symboler — [Binärfiler](README.md#native-binary) · [Agenter och MCP](README.md#agents-and-mcp)
- Undersök en enhets fasta programvara och kommunikation — [Fast programvara](README.md#firmware) · [Protokoll](README.md#protocol)
- Jämför metoder och resultat — [Jämförande studier](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) mäter hur väl AI-agenter kan återskapa en webbplats efter att ha utforskat den i en webbläsare. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) mäter hur agenterna utför vardagliga uppgifter i webbläsaren.

## Använd data

- I [API-indexet](https://awesomerea.org/api/v1/index.json) finns länkar till JSON- och CSV-filer för resurser, artiklar, kategorier och projekt som väntar på granskning.
- [catalog.json](https://awesomerea.org/catalog.json) innehåller de utvalda resurserna. Följ nya och ändrade poster via [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) är en webbplatskarta för språkmodeller. [llms-full.txt](https://awesomerea.org/llms-full.txt) samlar posterna i en Markdown-fil. På [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) finns data i formaten Parquet och JSONL.
- [Katalogens formatbeskrivning](data/README.md) anger fält, tillåtna värden och granskningskriterier.

## Bidra

Läs [handledningen för bidragsgivare](CONTRIBUTING.md) och välj ett formulär. Om du använder en programmeringsagent kan du också läsa [AGENTS.md](AGENTS.md) och [guiden för pull requests](docs/agent-contributing.md).

[Föreslå en resurs](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Rekommendera en artikel](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Rätta en översättning](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Rapportera en inaktuell post](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Om samlingen

Samlingen har fått sitt namn efter [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), ett fristående projekt med ett kommandoradsgränssnitt och en MCP-server. Märkningen REA i katalogen syftar på det projektet.

Samlingens egna texter och kod omfattas av [MIT-licensen](LICENSE). Varje länkat projekt har sin egen licens.

Använd [CITATION.cff](CITATION.cff) när du hänvisar till samlingen. Ange originalkällan för verktyg och artiklar. För automatiskt beräknade antal anger du även commit-id eller datum för datainsamlingen.

[Insamlingsmetod](docs/source-scan.md) · [Byggstatus](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Till sidans början](#readme)
