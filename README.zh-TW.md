<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

這裡彙整網站、遊戲、應用程式、原生二進位檔、韌體與通訊協定的逆向工程工具、案例和研究論文。

[English](README.md) · [简体中文](README.zh-CN.md) · **繁體中文**

[站內搜尋](https://awesomerea.org/) · [瀏覽資源](https://awesomerea.org/resources/) · [案例](https://awesomerea.org/cases/) · [論文](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>其他語言的導讀</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · **繁體中文**

</details>

在 GitHub 上可直接瀏覽[英文資源目錄](README.md#resources)、[案例集](docs/cases.md)與[論文清單](docs/papers.md)。[儲存庫索引](docs/repositories/README.md)收錄自動掃描 README 找到、尚待審查的專案。

點選資源名稱即可前往原始來源。點選「Full entry」則可查看使用條件、限制、參考資料與[審查](https://awesomerea.org/about/)日期。

## 依任務尋找資源

- 檢視網站或應用程式的介面 — [網站](README.md#website) · [應用程式](README.md#app)
- 重建遊戲並比對編譯產物與原版的二進位檔 — [遊戲](README.md#game) · [遊戲重建案例](https://awesomerea.org/cases/#cases-game)
- 分析編譯後的程式碼或還原符號 — [原生二進位檔](README.md#native-binary) · [智慧代理與 MCP](README.md#agents-and-mcp)
- 研究裝置韌體與通訊方式 — [韌體](README.md#firmware) · [通訊協定](README.md#protocol)
- 比較研究方法與評估結果 — [比較研究](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) 評估 AI 代理透過瀏覽器探索網站後重建網站的能力。[ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) 則評估代理在瀏覽器中完成日常任務的表現。

## 使用資料

- [API 索引](https://awesomerea.org/api/v1/index.json)提供資源、論文、類別與待審項目的 JSON 和 CSV 檔案。
- [catalog.json](https://awesomerea.org/catalog.json) 收錄經過篩選的資源。透過 [JSON Feed](https://awesomerea.org/feed.json) 可追蹤新增項目與更新內容。
- [llms.txt](https://awesomerea.org/llms.txt) 是供語言模型使用的網站地圖，[llms-full.txt](https://awesomerea.org/llms-full.txt) 將精選項目整合為單一 Markdown 檔案。也可以從 [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) 下載 Parquet 和 JSONL 格式的資料。
- [目錄格式說明](data/README.md)列出各欄位的定義、允許的值與審查準則。

## 參與貢獻

請先閱讀[貢獻指南](CONTRIBUTING.md)，再選擇合適的表單。使用程式設計代理時，也請參閱 [AGENTS.md](AGENTS.md) 與[提交合併請求的說明](docs/agent-contributing.md)。

[推薦資源](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [推薦論文](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [修正翻譯](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [回報過時資訊](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## 關於本合集

合集名稱取自提供命令列介面與 MCP 伺服器的獨立專案 [REA](https://github.com/morluto/rea)（Reverse Engineer Anything）。資源標籤中的 REA 指的就是該專案。

本合集的原創說明與程式碼採用 [MIT](LICENSE) 授權條款。各連結專案沿用自己的授權條款。

引用整份合集時，請使用 [CITATION.cff](CITATION.cff)。引用個別工具或論文時，請註明原始來源。引用自動掃描的統計數字時，請附上提交識別碼或資料快照日期。

[自動掃描方法](docs/source-scan.md) · [建置狀態](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [回到頁首](#readme)
