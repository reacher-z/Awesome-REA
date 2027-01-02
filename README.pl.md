<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Narzędzia, studia przypadków i publikacje naukowe na temat inżynierii wstecznej stron internetowych, gier, aplikacji, natywnych plików binarnych, oprogramowania układowego i protokołów komunikacyjnych.

[English](README.md) · [简体中文](README.zh-CN.md) · **Polski**

[Szukaj w serwisie](https://awesomerea.org/) · [Zasoby](https://awesomerea.org/resources/) · [Studia przypadków](https://awesomerea.org/cases/) · [Publikacje](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Przewodniki w innych językach</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · **Polski** · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Na GitHubie znajdziesz [katalog w języku angielskim](README.md#resources), [studia przypadków](docs/cases.md) i [bibliografię](docs/papers.md). [Indeks repozytoriów](docs/repositories/README.md) zawiera projekty wykryte podczas automatycznej analizy plików README, które czekają na weryfikację.

Nazwa zasobu prowadzi do oryginalnego źródła. Odnośnik „Full entry” otwiera kartę z wymaganiami, ograniczeniami, listą źródeł i datą ich [weryfikacji](https://awesomerea.org/about/).

## Wyszukiwanie według zadania

- Zbadaj interfejs strony lub aplikacji — [Strony internetowe](README.md#website) · [Aplikacje](README.md#app)
- Odtwórz grę i porównaj wynikowy plik binarny z oryginałem — [Gry](README.md#game) · [Przykłady rekonstrukcji gier](https://awesomerea.org/cases/#cases-game)
- Przeanalizuj skompilowany kod lub odtwórz symbole — [Pliki binarne](README.md#native-binary) · [Agenci i MCP](README.md#agents-and-mcp)
- Zbadaj oprogramowanie urządzenia i sposób komunikacji — [Oprogramowanie układowe](README.md#firmware) · [Protokoły](README.md#protocol)
- Porównaj metody i wyniki oceny — [Badania porównawcze](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) sprawdza, czy agenci AI potrafią odtworzyć witrynę po zapoznaniu się z nią w przeglądarce. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) ocenia, jak radzą sobie z codziennymi zadaniami w przeglądarce.

## Korzystanie z danych

- [Indeks API](https://awesomerea.org/api/v1/index.json) udostępnia odnośniki do plików JSON i CSV z zasobami, publikacjami, kategoriami i projektami oczekującymi na weryfikację.
- Plik [catalog.json](https://awesomerea.org/catalog.json) zawiera wybrane zasoby. Kanał [JSON Feed](https://awesomerea.org/feed.json) pozwala śledzić nowe wpisy i zmiany.
- Plik [llms.txt](https://awesomerea.org/llms.txt) zawiera mapę witryny, a [llms-full.txt](https://awesomerea.org/llms-full.txt) gromadzi wpisy w formacie Markdown. Dane w formatach Parquet i JSONL można pobrać z [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- [Opis formatu katalogu](data/README.md) określa pola, dopuszczalne wartości i kryteria weryfikacji.

## Jak pomóc

Przeczytaj [przewodnik dla współtwórców](CONTRIBUTING.md) i wybierz formularz. Jeśli korzystasz z agenta programistycznego, zajrzyj też do [AGENTS.md](AGENTS.md) oraz [instrukcji przygotowania pull requestu](docs/agent-contributing.md).

[Zaproponuj zasób](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Poleć publikację](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Popraw tłumaczenie](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Zgłoś nieaktualny wpis](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## O kolekcji

Nazwa kolekcji pochodzi od niezależnego projektu [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), który udostępnia interfejs wiersza poleceń i serwer MCP. Oznaczenia REA w katalogu odnoszą się do tego projektu.

Oryginalne opisy i kod kolekcji są dostępne na licencji [MIT](LICENSE). Każdy z wymienionych projektów zachowuje własną licencję.

Aby zacytować kolekcję, skorzystaj z [CITATION.cff](CITATION.cff). W przypadku narzędzi i publikacji podaj źródła pierwotne. Przy wynikach automatycznego zliczania podaj identyfikator commitu lub datę zebrania danych.

[Metoda zbierania danych](docs/source-scan.md) · [Stan kompilacji](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Na górę strony](#readme)
