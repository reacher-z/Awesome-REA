<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything — ferramentas, estudos de caso e artigos sobre engenharia reversa" width="960"></picture></a></h1>

Uma coleção de ferramentas, estudos de caso e artigos de pesquisa sobre engenharia reversa de sites, jogos, aplicativos, binários nativos, firmware e protocolos de comunicação.

[English](README.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md) · **Português (Brasil)**

**[Pesquisar no site](https://awesomerea.org/)** · **[Recursos](https://awesomerea.org/resources/)** · **[Estudos de caso](https://awesomerea.org/cases/)** · **[Artigos](https://awesomerea.org/papers/)** · **[API](https://awesomerea.org/api/)** · **[Sugerir um recurso](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)** · **[Como contribuir](#como-contribuir)**

No GitHub, consulte o [catálogo em inglês](README.md#resources), os [estudos de caso](docs/cases.md) e a [bibliografia](docs/papers.md). O nome de cada recurso leva à fonte original. O link “Full entry” abre a ficha com os requisitos, as limitações, as fontes consultadas e a data da revisão.

O [índice de repositórios](docs/repositories/README.md) reúne projetos encontrados na análise automática de arquivos README. Esses registros ainda aguardam revisão.

## Buscar por tarefa

| Tarefa                                                         | Onde procurar                                                                                  |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Examinar a interface de um site ou aplicativo                  | [Sites](README.md#website) · [Aplicativos](README.md#app)                                      |
| Reconstruir um jogo e comparar o binário gerado com o original | [Jogos](README.md#game) · [Estudos de caso de jogos](https://awesomerea.org/cases/#cases-game) |
| Analisar código compilado ou recuperar símbolos                | [Binários nativos](README.md#native-binary) · [Agentes e MCP](README.md#agents-and-mcp)        |
| Investigar o firmware de um dispositivo ou seus protocolos     | [Firmware](README.md#firmware) · [Protocolos](README.md#protocol)                              |
| Comparar métodos e resultados de avaliação                     | [Estudos comparativos](https://awesomerea.org/survey/#comparative-studies)                     |

O [WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) avalia se agentes de IA conseguem reconstruir sites ao explorá-los pelo navegador. O [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) avalia como os agentes executam tarefas cotidianas no navegador. A coleção [Awesome Computer-Use Agents](https://github.com/reacher-z/Awesome-CUA) reúne artigos, modelos, conjuntos de dados, benchmarks e ferramentas para agentes que operam computadores.

## Usar os dados

- O arquivo [llms.txt](https://awesomerea.org/llms.txt) oferece um mapa do site para modelos de linguagem. O [llms-full.txt](https://awesomerea.org/llms-full.txt) reúne os registros selecionados em um único arquivo Markdown.
- O [índice da API](https://awesomerea.org/api/v1/index.json) traz links para as exportações em JSON e CSV de recursos, artigos, categorias e candidatos que aguardam revisão.
- O arquivo [catalog.json](https://awesomerea.org/catalog.json) contém o catálogo de recursos selecionados. Acompanhe as inclusões e atualizações pelo [JSON Feed](https://awesomerea.org/feed.json).
- O [conjunto de dados no Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) disponibiliza recursos, artigos, estudos de caso e registros da coleta automática nos formatos Parquet e JSONL.
- A [especificação do catálogo](data/README.md) descreve os campos, os valores aceitos e os critérios de revisão.

## Como contribuir

Consulte o [guia de contribuição](CONTRIBUTING.md) e escolha o formulário adequado.

- [Sugerir um recurso](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)
- [Recomendar um artigo de pesquisa](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml)
- [Corrigir uma tradução](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml)
- [Informar que um registro está desatualizado](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

Se você usa um agente de programação, consulte as [instruções do repositório](AGENTS.md) e o [guia para preparar um pull request](docs/agent-contributing.md).

## Sobre a coleção

O nome da coleção vem do [REA (Reverse Engineer Anything)](https://github.com/morluto/rea), um projeto independente que oferece uma interface de linha de comando e um servidor MCP. Os rótulos do catálogo que mencionam REA, como “Official REA documentation”, referem-se a esse projeto.

O código e as descrições originais desta coleção são distribuídos sob a [licença MIT](LICENSE). Cada projeto listado mantém sua própria licença.

Para citar a coleção, use os [metadados de citação](CITATION.cff). Para citar um artigo ou uma ferramenta, use a fonte original. Ao divulgar números da coleta automática, informe o identificador do commit ou a data da coleta.

O [AI Can What?](https://aicanwhat.com/) reúne jogos, sites e aplicativos criados com IA, além de recursos para treinar e avaliar agentes. O [repositório de referências](https://github.com/reacher-z/citation) oferece citações em BibTeX do WebsiteBench e de trabalhos relacionados. Os [registros estruturados](https://huggingface.co/datasets/AgPerry/agentic-ai-citations) estão disponíveis no Hugging Face.

[Método de revisão](https://awesomerea.org/about/) · [Coleta automática](docs/source-scan.md) · [Status da compilação](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Histórico de estrelas](https://www.star-history.com/#reacher-z/Awesome-REA&Date) · [Voltar ao início](#readme)
