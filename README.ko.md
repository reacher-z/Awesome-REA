<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

웹사이트, 게임, 앱, 네이티브 바이너리, 펌웨어, 통신 프로토콜의 리버스 엔지니어링에 쓰이는 도구와 사례, 연구 논문을 모았습니다.

[English](README.md) · [简体中文](README.zh-CN.md) · **한국어**

[사이트 검색](https://awesomerea.org/) · [자료](https://awesomerea.org/resources/) · [사례](https://awesomerea.org/cases/) · [논문](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>다른 언어로 읽기</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · **한국어** · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

GitHub에서 [영문 자료 목록](README.md#resources), [사례 모음](docs/cases.md), [논문 목록](docs/papers.md)을 볼 수 있습니다. [저장소 색인](docs/repositories/README.md)에는 README를 자동으로 분석해 찾은 프로젝트 중 아직 검토하지 않은 항목이 실려 있습니다.

자료 이름을 누르면 원본으로 이동합니다. ‘Full entry’를 누르면 사용 조건, 제약 사항, 참고한 출처와 [검토](https://awesomerea.org/about/) 날짜를 확인할 수 있습니다.

## 작업별 자료 찾기

- 웹사이트나 앱의 인터페이스 조사 — [웹사이트](README.md#website) · [앱](README.md#app)
- 게임을 재구현하고 빌드한 바이너리를 원본과 비교 — [게임](README.md#game) · [게임 재구현 사례](https://awesomerea.org/cases/#cases-game)
- 컴파일된 코드 분석 및 심벌 복원 — [네이티브 바이너리](README.md#native-binary) · [에이전트와 MCP](README.md#agents-and-mcp)
- 기기 펌웨어와 통신 방식 조사 — [펌웨어](README.md#firmware) · [프로토콜](README.md#protocol)
- 연구 방법과 평가 결과 비교 — [비교 연구](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench)는 AI 에이전트가 브라우저로 탐색한 사이트를 얼마나 잘 재구현하는지 평가합니다. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench)는 브라우저에서 일상적인 작업을 수행하는 능력을 평가합니다.

## 데이터 활용하기

- [API 색인](https://awesomerea.org/api/v1/index.json)에서 자료, 논문, 분류, 검토 대기 항목을 JSON 또는 CSV로 내려받을 수 있습니다.
- [catalog.json](https://awesomerea.org/catalog.json)에는 선별한 자료가 담겨 있습니다. [JSON Feed](https://awesomerea.org/feed.json)로 새 항목과 변경 사항을 구독할 수 있습니다.
- [llms.txt](https://awesomerea.org/llms.txt)는 언어 모델용 사이트맵이며, [llms-full.txt](https://awesomerea.org/llms-full.txt)는 선별한 항목을 하나의 Markdown 파일로 제공합니다. [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA)에서는 Parquet과 JSONL 형식으로 받을 수 있습니다.
- [목록 형식 문서](data/README.md)에서 필드 정의, 허용값, 검토 기준을 확인하세요.

## 기여하기

[기여 안내서](CONTRIBUTING.md)를 읽고 알맞은 양식을 선택하세요. 코딩 에이전트를 사용한다면 [AGENTS.md](AGENTS.md)와 [풀 리퀘스트 작성 안내서](docs/agent-contributing.md)도 참고하세요.

[자료 추천](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [논문 추천](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [번역 수정](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [오래된 정보 신고](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## 이 모음에 관하여

이 모음의 이름은 명령줄 인터페이스와 MCP 서버를 제공하는 별도 프로젝트인 [REA](https://github.com/morluto/rea)(Reverse Engineer Anything)에서 따왔습니다. 항목에 표시된 REA는 이 프로젝트를 가리킵니다.

이 저장소에서 작성한 설명과 코드에는 [MIT](LICENSE) 라이선스가 적용됩니다. 연결된 프로젝트에는 각 프로젝트의 라이선스가 적용됩니다.

모음 전체를 인용할 때는 [CITATION.cff](CITATION.cff)를 사용하세요. 도구와 논문은 원문을 인용하고, 자동 집계 수치에는 커밋 ID나 데이터 수집 날짜를 명시하세요.

[자동 수집 방법](docs/source-scan.md) · [빌드 상태](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [맨 위로](#readme)
