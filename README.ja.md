<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything — リバースエンジニアリングのツール、事例、論文" width="960"></picture></a></h1>

ウェブサイト、ゲーム、アプリ、ネイティブバイナリ、ファームウェア、通信プロトコルを対象に、リバースエンジニアリングのツール、事例、研究論文を集めています。

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語**

**[サイト内検索](https://awesomerea.org/)** · **[リソース](https://awesomerea.org/resources/)** · **[事例](https://awesomerea.org/cases/)** · **[論文](https://awesomerea.org/papers/)** · **[API](https://awesomerea.org/api/)** · **[リソースを推薦する](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)** · **[貢献する](#貢献する)**

GitHub で一覧を読むには、[英語版のリソース一覧](README.md#resources)、[事例集](docs/cases.md)、[論文一覧](docs/papers.md)をご覧ください。各項目の「Full entry」から、利用条件、制約、確認に使った一次資料とその確認日を参照できます。[リポジトリ索引](docs/repositories/README.md)には、README の自動スキャンで見つかった未審査の候補を掲載しています。

## 目的別に探す

| 目的                        | 参照先                                                                              |
| ------------------------- | -------------------------------------------------------------------------------- |
| ウェブサイトやアプリのインターフェースを調べる   | [ウェブサイト](README.md#website) · [アプリ](README.md#app)                               |
| ゲームを再構築し、原版とバイナリを照合する     | [ゲーム関連のツール](README.md#game) · [ゲームの事例](https://awesomerea.org/cases/#cases-game) |
| コンパイル済みのコードを解析し、シンボルを復元する | [ネイティブバイナリ](README.md#native-binary) · [エージェントと MCP](README.md#agents-and-mcp)   |
| ファームウェアや機器の通信方式を調べる       | [ファームウェア](README.md#firmware) · [通信プロトコル](README.md#protocol)                    |
| 手法や評価結果を比較する              | [比較研究のサーベイ](https://awesomerea.org/survey/#comparative-studies)                  |

ブラウザを使う AI エージェントの評価には、ウェブサイトの再構築を扱う [WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) と、日常のタスクを扱う [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) があります。[Awesome Computer-Use Agents](https://github.com/reacher-z/Awesome-CUA) には関連する論文、モデル、データセット、ベンチマーク、ツールがまとまっています。

## データを利用する

- [llms.txt](https://awesomerea.org/llms.txt) は言語モデル向けのサイトマップです。[llms-full.txt](https://awesomerea.org/llms-full.txt) では選定済みの項目を一つの Markdown ファイルで読めます。
- [API 索引](https://awesomerea.org/api/v1/index.json) から、リソース、論文、カテゴリ、未審査の候補を JSON または CSV で取得できます。
- [catalog.json](https://awesomerea.org/catalog.json) には選定済みのリソースを収録しています。[JSON Feed](https://awesomerea.org/feed.json) で追加や更新を追跡できます。
- [Hugging Face のデータセット](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) では、リソース、論文、事例、自動収集の記録を Parquet と JSONL で配布しています。
- [カタログの仕様](data/README.md)で各フィールドの定義、使用できる値、審査基準を確認できます。

## 貢献する

[貢献ガイド](CONTRIBUTING.md)を確認し、目的に合ったフォームを選んでください。

- [リソースを推薦する](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml)
- [論文を推薦する](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml)
- [翻訳を修正する](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml)
- [古い情報を報告する](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

コーディングエージェントを使う場合は、[リポジトリの作業手順](AGENTS.md)と[プルリクエストの作成ガイド](docs/agent-contributing.md)もご覧ください。

## このコレクションについて

コレクションの名前は、CLI と MCP を提供する独立したプロジェクト [REA（Reverse Engineer Anything）](https://github.com/morluto/rea) に由来します。各項目のタグや「Official REA documentation」などのラベルにある REA は、このプロジェクトを指します。

このリポジトリ独自の解説とコードには [MIT ライセンス](LICENSE) が適用されます。リンク先のプロジェクトにはそれぞれのライセンスが適用されます。

コレクション全体を引用する際は、[引用情報](CITATION.cff)をお使いください。個別の論文やツールは一次資料を引用し、自動スキャンに基づく件数にはコミット ID または集計日を添えてください。

[AI Can What?](https://aicanwhat.com/) では、AI が作成したゲームやウェブサイト、アプリのほか、エージェントの学習・評価用リソースを探せます。WebsiteBench や関連研究の BibTeX は[引用情報のリポジトリ](https://github.com/reacher-z/citation)で、構造化データは [Hugging Face](https://huggingface.co/datasets/AgPerry/agentic-ai-citations) で入手できます。

[選定方法](https://awesomerea.org/about/) · [自動スキャンの方法](docs/source-scan.md) · [ビルド状況](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [スター数の推移](https://www.star-history.com/#reacher-z/Awesome-REA&Date) · [ページの先頭に戻る](#readme)
