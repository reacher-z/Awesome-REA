<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Outils, études de cas et articles de recherche sur la rétro-ingénierie des sites web, jeux, applications, binaires natifs, micrologiciels et protocoles de communication.

[English](README.md) · [简体中文](README.zh-CN.md) · **Français**

[Rechercher](https://awesomerea.org/) · [Ressources](https://awesomerea.org/resources/) · [Études de cas](https://awesomerea.org/cases/) · [Articles](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Guides dans d’autres langues</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · **Français** · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Sur GitHub, consultez le [catalogue en anglais](README.md#resources), les [études de cas](docs/cases.md) et la [bibliographie](docs/papers.md). L’[index des dépôts](docs/repositories/README.md) regroupe les projets repérés automatiquement dans les fichiers README et qui restent à examiner.

Le nom d’une ressource renvoie à sa source. Le lien « Full entry » ouvre la fiche détaillée avec les prérequis, les limites, les sources consultées et la date de leur [examen](https://awesomerea.org/about/).

## Trouver une ressource par tâche

- Examiner une interface — [Sites web](README.md#website) · [Applications](README.md#app)
- Reconstruire un jeu et comparer le binaire obtenu à l’original — [Jeux](README.md#game) · [Études de cas](https://awesomerea.org/cases/#cases-game)
- Analyser du code compilé ou retrouver des symboles — [Binaires natifs](README.md#native-binary) · [Agents et MCP](README.md#agents-and-mcp)
- Étudier un appareil et ses communications — [Micrologiciels](README.md#firmware) · [Protocoles](README.md#protocol)
- Comparer les méthodes et leurs résultats — [Études comparatives](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) évalue la capacité des agents à reconstruire un site en l’explorant dans un navigateur. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) mesure leurs performances sur des tâches courantes de navigation.

## Utiliser les données

- L’[index de l’API](https://awesomerea.org/api/v1/index.json) donne accès aux fichiers JSON et CSV des ressources, articles, catégories et projets en attente d’examen.
- Consultez le catalogue dans [catalog.json](https://awesomerea.org/catalog.json) et suivez les ajouts et modifications via [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) présente le plan du site et [llms-full.txt](https://awesomerea.org/llms-full.txt) rassemble les fiches en Markdown. Les données sont disponibles en Parquet et JSONL sur [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- Le [format du catalogue](data/README.md) définit les champs, les valeurs possibles et les critères de sélection.

## Contribuer

Consultez le [guide de contribution](CONTRIBUTING.md), puis choisissez un formulaire. Si vous utilisez un agent de programmation, lisez aussi [AGENTS.md](AGENTS.md) et le [guide de soumission](docs/agent-contributing.md).

[Proposer une ressource](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Recommander un article](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Corriger une traduction](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Signaler une fiche obsolète](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## À propos

La collection doit son nom au projet [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), qui fournit une interface en ligne de commande et un serveur MCP. Les mentions de REA dans les fiches désignent ce projet.

Les textes originaux et le code de la collection sont sous licence [MIT](LICENSE). Chaque projet référencé conserve sa propre licence.

Pour citer la collection, utilisez [CITATION.cff](CITATION.cff). Citez les sources originales des outils et articles. Pour les chiffres issus de l’analyse automatique, précisez la date du relevé ou l’identifiant du commit.

[Méthode de collecte](docs/source-scan.md) · [État de la compilation](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Haut de page](#readme)
