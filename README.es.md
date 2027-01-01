<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything — herramientas, casos y artículos de investigación sobre ingeniería inversa" width="960"></picture></a></h1>

Una colección de herramientas, casos prácticos y artículos de investigación sobre ingeniería inversa de sitios web, juegos, aplicaciones, binarios nativos, firmware y protocolos de comunicación.

[English](README.md) · [简体中文](README.zh-CN.md) · **Español** · [Português (Brasil)](README.pt-BR.md)

**[Buscar en el sitio](https://awesomerea.org/)** · **[Recursos](https://awesomerea.org/resources/)** · **[Casos](https://awesomerea.org/cases/)** · **[Artículos](https://awesomerea.org/papers/)** · **[API](https://awesomerea.org/api/)** · **[Proponer un recurso](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)** · **[Cómo contribuir](#cómo-contribuir)**

En GitHub puedes consultar el [catálogo en inglés](README.md#resources), los [casos prácticos](docs/cases.md) y la [bibliografía](docs/papers.md). El nombre de cada recurso lleva a la fuente original. El enlace «Full entry» abre la ficha con los requisitos, las limitaciones, las fuentes consultadas y la fecha de revisión.

El [índice de repositorios](docs/repositories/README.md) reúne proyectos detectados mediante el análisis automático de archivos README. Estas entradas están pendientes de revisión.

## Buscar por tarea

| Tarea                                                               | Dónde buscar                                                                            |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Examinar la interfaz de un sitio web o una aplicación               | [Sitios web](README.md#website) · [Aplicaciones](README.md#app)                         |
| Reconstruir un juego y comparar el binario generado con el original | [Juegos](README.md#game) · [Casos de juegos](https://awesomerea.org/cases/#cases-game)  |
| Analizar código compilado o recuperar símbolos                      | [Binarios nativos](README.md#native-binary) · [Agentes y MCP](README.md#agents-and-mcp) |
| Investigar el firmware de un dispositivo o sus protocolos           | [Firmware](README.md#firmware) · [Protocolos](README.md#protocol)                       |
| Comparar métodos y resultados de evaluación                         | [Estudios comparativos](https://awesomerea.org/survey/#comparative-studies)             |

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) evalúa si los agentes de IA pueden reconstruir sitios web explorándolos en un navegador. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) evalúa cómo resuelven tareas cotidianas en el navegador. [Awesome Computer-Use Agents](https://github.com/reacher-z/Awesome-CUA) reúne artículos, modelos, conjuntos de datos, pruebas de evaluación y herramientas para agentes que usan ordenadores.

## Usar los datos

- [llms.txt](https://awesomerea.org/llms.txt) ofrece un mapa del sitio para modelos de lenguaje. [llms-full.txt](https://awesomerea.org/llms-full.txt) reúne las entradas seleccionadas en un único archivo Markdown.
- El [índice de la API](https://awesomerea.org/api/v1/index.json) enlaza las exportaciones en JSON y CSV de recursos, artículos, categorías y candidatos pendientes de revisión.
- [catalog.json](https://awesomerea.org/catalog.json) contiene el catálogo de recursos seleccionados. [JSON Feed](https://awesomerea.org/feed.json) permite seguir las incorporaciones y los cambios.
- El [conjunto de datos en Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) ofrece recursos, artículos, casos y registros de descubrimiento en Parquet y JSONL.
- La [especificación del catálogo](data/README.md) describe los campos, los valores admitidos y los criterios de revisión.

## Cómo contribuir

Consulta la [guía de contribución](CONTRIBUTING.md) y elige el formulario correspondiente.

- [Proponer un recurso](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)
- [Recomendar un artículo de investigación](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml)
- [Corregir una traducción](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml)
- [Avisar de una entrada desactualizada](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

Si usas un agente de programación, consulta las [instrucciones del repositorio](AGENTS.md) y la [guía para preparar una solicitud de cambios](docs/agent-contributing.md).

## Acerca de la colección

La colección toma su nombre de [REA (Reverse Engineer Anything)](https://github.com/morluto/rea), un proyecto independiente que ofrece una interfaz de línea de comandos y un servidor MCP. Las etiquetas del catálogo que mencionan REA, como «Official REA documentation», se refieren a ese proyecto.

El código y las descripciones originales de esta colección se distribuyen bajo la [licencia MIT](LICENSE). Cada proyecto enlazado conserva su propia licencia.

Para citar la colección, utiliza los [metadatos de citación](CITATION.cff). Para citar un artículo o una herramienta, remite a su fuente original. Si publicas cifras del análisis automático, indica el identificador del commit o la fecha de la captura de datos.

[AI Can What?](https://aicanwhat.com/) reúne juegos, sitios web y aplicaciones creados con IA, además de recursos para entrenar y evaluar agentes. El [repositorio de referencias](https://github.com/reacher-z/citation) ofrece citas en BibTeX de WebsiteBench y trabajos relacionados. Los [registros estructurados](https://huggingface.co/datasets/AgPerry/agentic-ai-citations) están disponibles en Hugging Face.

[Método de revisión](https://awesomerea.org/about/) · [Análisis automático](docs/source-scan.md) · [Estado de la compilación](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Historial de estrellas](https://www.star-history.com/#reacher-z/Awesome-REA&Date) · [Volver al inicio](#readme)
