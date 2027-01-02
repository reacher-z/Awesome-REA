<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

Kumpulan alat, studi kasus, dan artikel penelitian tentang rekayasa balik situs web, gim, aplikasi, berkas biner natif, firmware, dan protokol komunikasi.

[English](README.md) · [简体中文](README.zh-CN.md) · **Bahasa Indonesia**

[Cari di situs](https://awesomerea.org/) · [Sumber daya](https://awesomerea.org/resources/) · [Studi kasus](https://awesomerea.org/cases/) · [Artikel](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>Panduan dalam bahasa lain</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · **Bahasa Indonesia** · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

Di GitHub, Anda dapat membaca [katalog berbahasa Inggris](README.md#resources), [kumpulan studi kasus](docs/cases.md), dan [daftar pustaka](docs/papers.md). [Indeks repositori](docs/repositories/README.md) memuat proyek yang ditemukan melalui pemindaian otomatis berkas README dan masih menunggu peninjauan.

Klik nama sumber daya untuk membuka sumber aslinya. Tautan “Full entry” menampilkan prasyarat, keterbatasan, sumber rujukan, dan tanggal [peninjauan](https://awesomerea.org/about/).

## Cari berdasarkan tugas

- Memeriksa antarmuka situs web atau aplikasi — [Situs web](README.md#website) · [Aplikasi](README.md#app)
- Membangun ulang gim dan membandingkan berkas binernya dengan versi asli — [Gim](README.md#game) · [Studi kasus gim](https://awesomerea.org/cases/#cases-game)
- Menganalisis kode hasil kompilasi atau memulihkan simbol — [Biner natif](README.md#native-binary) · [Agen dan MCP](README.md#agents-and-mcp)
- Meneliti firmware dan komunikasi perangkat — [Firmware](README.md#firmware) · [Protokol](README.md#protocol)
- Membandingkan metode dan hasil evaluasi — [Studi perbandingan](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) menguji kemampuan agen AI untuk membangun ulang situs setelah menjelajahinya melalui peramban. [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) mengukur kemampuan agen dalam menyelesaikan tugas sehari-hari di peramban.

## Menggunakan data

- [Indeks API](https://awesomerea.org/api/v1/index.json) menyediakan tautan ke berkas JSON dan CSV untuk sumber daya, artikel, kategori, dan kandidat yang menunggu peninjauan.
- [catalog.json](https://awesomerea.org/catalog.json) memuat sumber daya pilihan. Ikuti penambahan dan perubahan melalui [JSON Feed](https://awesomerea.org/feed.json).
- [llms.txt](https://awesomerea.org/llms.txt) berisi peta situs untuk model bahasa. [llms-full.txt](https://awesomerea.org/llms-full.txt) menghimpun entri pilihan dalam satu berkas Markdown. Data tersedia dalam format Parquet dan JSONL di [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA).
- [Spesifikasi katalog](data/README.md) menjelaskan setiap kolom, nilai yang diizinkan, dan kriteria peninjauan.

## Cara berkontribusi

Baca [panduan kontribusi](CONTRIBUTING.md) dan pilih formulir yang sesuai. Jika menggunakan agen pemrograman, baca juga [AGENTS.md](AGENTS.md) dan [panduan pengajuan pull request](docs/agent-contributing.md).

[Usulkan sumber daya](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [Rekomendasikan artikel](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [Perbaiki terjemahan](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [Laporkan informasi usang](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## Tentang koleksi ini

Nama koleksi ini diambil dari [REA](https://github.com/morluto/rea) (Reverse Engineer Anything), proyek tersendiri yang menyediakan antarmuka baris perintah dan server MCP. Label REA dalam katalog merujuk pada proyek tersebut.

Teks asli dan kode koleksi ini menggunakan lisensi [MIT](LICENSE). Setiap proyek yang ditautkan tetap menggunakan lisensinya masing-masing.

Gunakan [CITATION.cff](CITATION.cff) untuk mengutip koleksi ini. Untuk alat dan artikel, kutip sumber aslinya. Saat mengutip hasil penghitungan otomatis, cantumkan ID commit atau tanggal pengambilan data.

[Metode pemindaian](docs/source-scan.md) · [Status build](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [Kembali ke atas](#readme)
