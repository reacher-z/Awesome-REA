<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

<div dir="rtl">

مجموعة من الأدوات ودراسات الحالة والأبحاث في الهندسة العكسية لمواقع الويب والألعاب والتطبيقات والملفات الثنائية الأصلية والبرامج الثابتة وبروتوكولات الاتصال.

[English](README.md) · [简体中文](README.zh-CN.md) · **العربية**

[البحث في الموقع](https://awesomerea.org/) · [الموارد](https://awesomerea.org/resources/) · [دراسات الحالة](https://awesomerea.org/cases/) · [الأبحاث](https://awesomerea.org/papers/) · [واجهة البرمجة](https://awesomerea.org/api/)

<details>
<summary>أدلة بلغات أخرى</summary>

**العربية** · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

يمكنك تصفّح [الفهرس الإنجليزي](README.md#resources) و[دراسات الحالة](docs/cases.md) و[قائمة الأبحاث](docs/papers.md) على GitHub. يضم [فهرس المستودعات](docs/repositories/README.md) مشاريع عُثر عليها بفحص ملفات README آليًا وما زالت بانتظار المراجعة.

ينقلك اسم المورد إلى مصدره الأصلي. يفتح رابط «Full entry» صفحة توضّح المتطلبات والقيود والمصادر وتاريخ [مراجعتها](https://awesomerea.org/about/).

## البحث حسب المهمة

- دراسة واجهة موقع أو تطبيق — [مواقع الويب](README.md#website) · [التطبيقات](README.md#app)
- إعادة بناء لعبة ومقارنة الملف الثنائي الناتج بالأصل — [الألعاب](README.md#game) · [دراسات حالة عن الألعاب](https://awesomerea.org/cases/#cases-game)
- تحليل الشيفرة المترجمة أو استعادة الرموز — [الملفات الثنائية](README.md#native-binary) · [الوكلاء وبروتوكول MCP](README.md#agents-and-mcp)
- دراسة البرامج الثابتة وكيفية اتصال الأجهزة — [البرامج الثابتة](README.md#firmware) · [البروتوكولات](README.md#protocol)
- مقارنة المناهج ونتائج التقييم — [دراسات مقارنة](https://awesomerea.org/survey/#comparative-studies)

يقيس [WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) قدرة وكلاء الذكاء الاصطناعي على إعادة بناء موقع بعد استكشافه عبر المتصفح. ويقيّم [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) أداءهم في المهام اليومية على المتصفح.

## استخدام البيانات

- يوفّر [فهرس واجهة البرمجة](https://awesomerea.org/api/v1/index.json) روابط لملفات JSON وCSV تضم الموارد والأبحاث والفئات والمشاريع التي تنتظر المراجعة.
- يضم ملف [catalog.json](https://awesomerea.org/catalog.json) الموارد المختارة. ويمكن متابعة الإضافات والتعديلات عبر [JSON Feed](https://awesomerea.org/feed.json).
- يقدّم [llms.txt](https://awesomerea.org/llms.txt) خريطة للموقع مخصّصة للنماذج اللغوية، ويجمع [llms-full.txt](https://awesomerea.org/llms-full.txt) المدخلات المختارة في ملف Markdown واحد. وتتوفر البيانات بصيغتي Parquet وJSONL على [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- تشرح [مواصفات الفهرس](data/README.md) الحقول والقيم المسموح بها ومعايير المراجعة.

## كيفية المساهمة

اقرأ [دليل المساهمة](CONTRIBUTING.md) ثم اختر النموذج المناسب. إذا كنت تستخدم وكيلًا برمجيًا، فراجع أيضًا [AGENTS.md](AGENTS.md) و[دليل تقديم طلبات الدمج](docs/agent-contributing.md).

[اقتراح مورد](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [ترشيح بحث](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [تصحيح ترجمة](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [الإبلاغ عن معلومات قديمة](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## عن المجموعة

تستمد المجموعة اسمها من [REA](https://github.com/morluto/rea) (Reverse Engineer Anything)، وهو مشروع مستقل يوفّر واجهة سطر أوامر وخادم MCP. تشير وسوم REA في الفهرس إلى ذلك المشروع.

تخضع النصوص الأصلية والشيفرة الخاصة بالمجموعة لترخيص [MIT](LICENSE). ويحتفظ كل مشروع مرتبط بترخيصه الخاص.

استخدم [CITATION.cff](CITATION.cff) عند الاستشهاد بالمجموعة. وللأدوات والأبحاث، استشهد بالمصادر الأصلية. عند نقل إحصاءات الفحص الآلي، اذكر معرّف الالتزام في Git أو تاريخ جمع البيانات.

[منهجية الفحص](docs/source-scan.md) · [حالة البناء](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [العودة إلى الأعلى](#readme)

</div>
