<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Інструменти, практичні приклади й дослідження зі зворотної інженерії сайтів, ігор, застосунків, нативних двійкових файлів, вбудованого ПЗ та протоколів зв’язку.

[English](README.md) · [简体中文](README.zh-CN.md) · **Українська**

[Пошук на сайті](https://awesomerea.org/) · [Ресурси](https://awesomerea.org/resources/) · [Приклади](https://awesomerea.org/cases/) · [Статті](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Посібники іншими мовами</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · **Українська** · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

На GitHub доступні [англомовний каталог](README.md#resources), [приклади проєктів](docs/cases.md) і [список публікацій](docs/papers.md). В [індексі репозиторіїв](docs/repositories/README.md) зібрано проєкти, які виявлено під час автоматичного аналізу файлів README і які ще чекають на перевірку.

Назва ресурсу веде до першоджерела. За посиланням «Full entry» відкривається картка з вимогами, обмеженнями, переліком джерел і датою їх [перевірки](https://awesomerea.org/about/).

## Пошук за завданням

- Дослідити інтерфейс сайту або застосунку — [Сайти](README.md#website) · [Застосунки](README.md#app)
- Відтворити гру й порівняти отриманий двійковий файл з оригіналом — [Ігри](README.md#game) · [Приклади відтворення ігор](https://awesomerea.org/cases/#cases-game)
- Проаналізувати скомпільований код або відновити символи — [Двійкові файли](README.md#native-binary) · [Агенти й MCP](README.md#agents-and-mcp)
- Дослідити прошивку пристрою та обмін даними — [Прошивки](README.md#firmware) · [Протоколи](README.md#protocol)
- Порівняти методи й результати оцінювання — [Порівняльні дослідження](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) перевіряє, чи можуть ШІ-агенти відтворити сайт, дослідивши його в браузері. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) оцінює, як вони виконують повсякденні завдання в браузері.

## Робота з даними

- В [індексі API](https://awesomerea.org/api/v1/index.json) є посилання на файли JSON і CSV з ресурсами, статтями, категоріями та проєктами, які ще чекають на перевірку.
- Файл [catalog.json](https://awesomerea.org/catalog.json) містить відібрані ресурси. Стежити за доповненнями й змінами можна через [JSON Feed](https://awesomerea.org/feed.json).
- У [llms.txt](https://awesomerea.org/llms.txt) подано мапу сайту, а в [llms-full.txt](https://awesomerea.org/llms-full.txt) зібрано картки у форматі Markdown. Дані у форматах Parquet і JSONL доступні на [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- В [описі формату каталогу](data/README.md) наведено поля, допустимі значення та критерії перевірки.

## Як долучитися

Прочитайте [посібник для учасників](CONTRIBUTING.md) і виберіть форму. Якщо ви працюєте з агентом для програмування, перегляньте також [AGENTS.md](AGENTS.md) та [інструкцію з підготовки pull request](docs/agent-contributing.md).

[Запропонувати ресурс](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Порадити статтю](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Виправити переклад](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Повідомити про застарілий запис](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Про колекцію

Колекцію названо на честь [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), окремого проєкту з інтерфейсом командного рядка та сервером MCP. Позначки REA в каталозі стосуються цього проєкту.

Оригінальні описи й код колекції поширюються за ліцензією [MIT](LICENSE). Кожен проєкт у каталозі має власну ліцензію.

Для цитування колекції скористайтеся [CITATION.cff](CITATION.cff). Для статей та інструментів посилайтеся на першоджерела. Для автоматично отриманих підрахунків укажіть ідентифікатор коміту або дату зрізу даних.

[Методика збору даних](docs/source-scan.md) · [Стан збірки](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [На початок](#readme)
