<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Bộ sưu tập công cụ, nghiên cứu tình huống và bài báo khoa học về kỹ thuật dịch ngược trang web, trò chơi, ứng dụng, tệp nhị phân gốc, phần sụn và giao thức truyền thông.

[English](README.md) · [简体中文](README.zh-CN.md) · **Tiếng Việt**

[Tìm trên trang](https://awesomerea.org/) · [Tài nguyên](https://awesomerea.org/resources/) · [Tình huống](https://awesomerea.org/cases/) · [Bài báo](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Hướng dẫn bằng các ngôn ngữ khác</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · **Tiếng Việt** · [繁體中文](README.zh-TW.md)

</details>

Trên GitHub, bạn có thể xem [danh mục tiếng Anh](README.md#resources), [các trường hợp nghiên cứu](docs/cases.md) và [danh mục bài báo](docs/papers.md). [Chỉ mục kho mã](docs/repositories/README.md) liệt kê các dự án được tìm thấy khi quét tự động tệp README và đang chờ xét duyệt.

Tên tài nguyên dẫn đến nguồn gốc của tài liệu hoặc dự án. Liên kết “Full entry” mở trang chi tiết với các điều kiện sử dụng, giới hạn, nguồn tham khảo và ngày [xét duyệt](https://awesomerea.org/about/).

## Tìm theo công việc

- Khảo sát giao diện trang web hoặc ứng dụng — [Trang web](README.md#website) · [Ứng dụng](README.md#app)
- Tái tạo trò chơi và so sánh tệp nhị phân vừa biên dịch với bản gốc — [Trò chơi](README.md#game) · [Các trường hợp tái tạo trò chơi](https://awesomerea.org/cases/#cases-game)
- Phân tích mã đã biên dịch hoặc khôi phục ký hiệu — [Tệp nhị phân](README.md#native-binary) · [Tác tử và MCP](README.md#agents-and-mcp)
- Nghiên cứu phần sụn và cách thiết bị giao tiếp — [Phần sụn](README.md#firmware) · [Giao thức](README.md#protocol)
- So sánh phương pháp và kết quả đánh giá — [Nghiên cứu so sánh](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) đánh giá khả năng tái tạo một trang web của tác tử AI sau khi khám phá trang đó bằng trình duyệt. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) đánh giá cách tác tử thực hiện các tác vụ thường ngày trên trình duyệt.

## Sử dụng dữ liệu

- [Chỉ mục API](https://awesomerea.org/api/v1/index.json) cung cấp các tệp JSON và CSV về tài nguyên, bài báo, danh mục và các dự án đang chờ xét duyệt.
- [catalog.json](https://awesomerea.org/catalog.json) chứa các tài nguyên đã qua tuyển chọn. Theo dõi các mục mới và thay đổi qua [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) là sơ đồ trang web dành cho mô hình ngôn ngữ. [llms-full.txt](https://awesomerea.org/llms-full.txt) tập hợp các mục đã chọn trong một tệp Markdown. Bạn có thể tải dữ liệu ở định dạng Parquet và JSONL từ [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- [Đặc tả danh mục](data/README.md) mô tả các trường dữ liệu, giá trị hợp lệ và tiêu chí xét duyệt.

## Cách đóng góp

Đọc [hướng dẫn đóng góp](CONTRIBUTING.md) rồi chọn biểu mẫu phù hợp. Nếu dùng tác tử lập trình, hãy xem thêm [AGENTS.md](AGENTS.md) và [hướng dẫn gửi pull request](docs/agent-contributing.md).

[Đề xuất tài nguyên](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Giới thiệu bài báo](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Sửa bản dịch](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Báo thông tin lỗi thời](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Về bộ sưu tập

Tên bộ sưu tập bắt nguồn từ [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), một dự án độc lập cung cấp giao diện dòng lệnh và máy chủ MCP. Nhãn REA trong danh mục chỉ dự án này.

Mã nguồn và nội dung mô tả do nhóm biên soạn phát hành theo giấy phép [MIT](LICENSE). Mỗi dự án được liên kết giữ giấy phép riêng.

Khi trích dẫn bộ sưu tập, hãy dùng [CITATION.cff](CITATION.cff). Với công cụ và bài báo, hãy trích dẫn nguồn gốc. Khi dùng số liệu từ quá trình quét tự động, hãy ghi rõ mã commit hoặc ngày thu thập dữ liệu.

[Phương pháp quét](docs/source-scan.md) · [Trạng thái bản dựng](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Về đầu trang](#readme)
