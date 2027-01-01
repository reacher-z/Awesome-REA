<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Инструменты, практические примеры и исследования по обратной разработке сайтов, игр, приложений, нативных бинарных файлов, прошивок и протоколов связи.

[English](README.md) · [简体中文](README.zh-CN.md) · **Русский**

[Поиск по сайту](https://awesomerea.org/) · [Ресурсы](https://awesomerea.org/resources/) · [Примеры](https://awesomerea.org/cases/) · [Статьи](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Руководства на других языках</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · **Русский** · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

На GitHub доступны [каталог на английском языке](README.md#resources), [разборы проектов](docs/cases.md) и [список публикаций](docs/papers.md). В [указатель репозиториев](docs/repositories/README.md) попадают проекты, найденные при автоматическом анализе файлов README. Они ещё ждут проверки.

Название ресурса ведёт к первоисточнику. По ссылке «Full entry» открывается карточка с требованиями, ограничениями, перечнем источников и датой их [проверки](https://awesomerea.org/about/).

## Поиск по задачам

- Изучить интерфейс сайта или приложения — [Сайты](README.md#website) · [Приложения](README.md#app)
- Воссоздать игру и сравнить полученный бинарный файл с оригиналом — [Игры](README.md#game) · [Примеры реконструкции игр](https://awesomerea.org/cases/#cases-game)
- Проанализировать скомпилированный код или восстановить символы — [Бинарные файлы](README.md#native-binary) · [Агенты и MCP](README.md#agents-and-mcp)
- Изучить прошивку устройства и обмен данными — [Прошивки](README.md#firmware) · [Протоколы](README.md#protocol)
- Сопоставить методы и результаты оценки — [Сравнительные исследования](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) оценивает, могут ли ИИ-агенты воссоздать сайт, изучив его в браузере. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) проверяет, как агенты справляются с повседневными задачами в браузере.

## Работа с данными

- В [указателе API](https://awesomerea.org/api/v1/index.json) есть ссылки на выгрузки ресурсов, статей, категорий и ещё не проверенных проектов в форматах JSON и CSV.
- Файл [catalog.json](https://awesomerea.org/catalog.json) содержит отобранные ресурсы. За дополнениями и изменениями можно следить через [JSON Feed](https://awesomerea.org/feed.json).
- В [llms.txt](https://awesomerea.org/llms.txt) собрана карта сайта, а в [llms-full.txt](https://awesomerea.org/llms-full.txt) — все карточки в формате Markdown. Данные в форматах Parquet и JSONL доступны на [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- В [описании формата каталога](data/README.md) перечислены поля, допустимые значения и критерии проверки.

## Как принять участие

Прочитайте [руководство для участников](CONTRIBUTING.md) и выберите форму. Если вы используете агента для программирования, изучите также [AGENTS.md](AGENTS.md) и [инструкцию по подготовке pull request](docs/agent-contributing.md).

[Предложить ресурс](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Рекомендовать статью](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Исправить перевод](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Сообщить об устаревшей записи](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## О коллекции

Коллекция названа в честь [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), отдельного проекта с интерфейсом командной строки и сервером MCP. Пометки REA в каталоге относятся к этому проекту.

На оригинальные описания и код коллекции распространяется лицензия [MIT](LICENSE). У каждого проекта в каталоге своя лицензия.

Для ссылки на коллекцию используйте [CITATION.cff](CITATION.cff). При цитировании статей и инструментов ссылайтесь на первоисточники. Для результатов автоматического подсчёта укажите идентификатор коммита или дату снимка данных.

[Методика сбора](docs/source-scan.md) · [Статус сборки](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Наверх](#readme)
