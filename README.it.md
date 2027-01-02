<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Strumenti, casi di studio e articoli di ricerca sul reverse engineering di siti web, giochi, applicazioni, binari nativi, firmware e protocolli di comunicazione.

[English](README.md) · [简体中文](README.zh-CN.md) · **Italiano**

[Cerca nel sito](https://awesomerea.org/) · [Risorse](https://awesomerea.org/resources/) · [Casi di studio](https://awesomerea.org/cases/) · [Articoli](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Guide in altre lingue</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · **Italiano** · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Su GitHub puoi consultare il [catalogo in inglese](README.md#resources), i [casi di studio](docs/cases.md) e la [bibliografia](docs/papers.md). L’[indice dei repository](docs/repositories/README.md) raccoglie i progetti individuati tramite l’analisi automatica dei file README e ancora da esaminare.

Il nome della risorsa rimanda alla fonte originale. Il collegamento «Full entry» apre la scheda con i requisiti, i limiti, le fonti consultate e la data della [verifica](https://awesomerea.org/about/).

## Cerca per attività

- Esaminare un’interfaccia — [Siti web](README.md#website) · [Applicazioni](README.md#app)
- Ricostruire un gioco e confrontare il binario ottenuto con l’originale — [Giochi](README.md#game) · [Casi di studio sui giochi](https://awesomerea.org/cases/#cases-game)
- Analizzare codice compilato o recuperare simboli — [Binari nativi](README.md#native-binary) · [Agenti e MCP](README.md#agents-and-mcp)
- Studiare il firmware e le comunicazioni di un dispositivo — [Firmware](README.md#firmware) · [Protocolli](README.md#protocol)
- Confrontare metodi e risultati — [Studi comparativi](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) valuta se gli agenti di IA riescono a ricostruire un sito esplorandolo nel browser. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) ne valuta le prestazioni nelle attività quotidiane sul web.

## Usare i dati

- L’[indice delle API](https://awesomerea.org/api/v1/index.json) elenca i file JSON e CSV relativi a risorse, articoli, categorie e progetti in attesa di revisione.
- [catalog.json](https://awesomerea.org/catalog.json) contiene le risorse selezionate. Per seguire le aggiunte e le modifiche usa il [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) offre una mappa del sito e [llms-full.txt](https://awesomerea.org/llms-full.txt) riunisce le schede in formato Markdown. Su [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) trovi i dati in Parquet e JSONL.
- La [specifica del catalogo](data/README.md) descrive i campi, i valori ammessi e i criteri di revisione.

## Come contribuire

Leggi la [guida per i contributori](CONTRIBUTING.md) e scegli un modulo. Se usi un agente di programmazione, consulta anche [AGENTS.md](AGENTS.md) e la [guida alle pull request](docs/agent-contributing.md).

[Proponi una risorsa](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Consiglia un articolo](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Correggi una traduzione](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Segnala una scheda obsoleta](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Informazioni sulla raccolta

La raccolta prende il nome da [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), un progetto indipendente che offre un’interfaccia a riga di comando e un server MCP. Le etichette REA si riferiscono a quel progetto.

I testi originali e il codice della raccolta sono distribuiti con licenza [MIT](LICENSE). Ogni progetto collegato mantiene la propria licenza.

Per citare la raccolta usa [CITATION.cff](CITATION.cff). Per gli strumenti e gli articoli cita le fonti originali. Per i conteggi automatici indica l’identificativo del commit o la data di raccolta.

[Metodo di raccolta](docs/source-scan.md) · [Stato della build](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Torna in alto](#readme)
