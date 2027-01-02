<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

แหล่งรวมเครื่องมือ กรณีศึกษา และงานวิจัยด้านวิศวกรรมย้อนกลับสำหรับเว็บไซต์ เกม แอปพลิเคชัน ไฟล์ไบนารี เฟิร์มแวร์ และโพรโทคอลการสื่อสาร

[English](README.md) · [简体中文](README.zh-CN.md) · **ไทย**

[ค้นหาในเว็บไซต์](https://awesomerea.org/) · [แหล่งข้อมูล](https://awesomerea.org/resources/) · [กรณีศึกษา](https://awesomerea.org/cases/) · [บทความวิจัย](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>คู่มือภาษาอื่น</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [हिन्दी](README.hi.md) · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · **ไทย** · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

บน GitHub คุณสามารถดู[รายการแหล่งข้อมูลภาษาอังกฤษ](README.md#resources) [กรณีศึกษา](docs/cases.md) และ[บรรณานุกรม](docs/papers.md) ส่วน[ดัชนีคลังโค้ด](docs/repositories/README.md)รวบรวมโครงการที่พบจากการสแกนไฟล์ README โดยอัตโนมัติและยังรอการตรวจสอบ

คลิกชื่อรายการเพื่อเปิดแหล่งข้อมูลต้นฉบับ หรือเลือก “Full entry” เพื่อดูสิ่งที่ต้องเตรียม ข้อจำกัด แหล่งอ้างอิง และวันที่[ตรวจสอบข้อมูล](https://awesomerea.org/about/)

## ค้นหาตามงาน

- ตรวจสอบส่วนติดต่อผู้ใช้ของเว็บไซต์หรือแอป — [เว็บไซต์](README.md#website) · [แอปพลิเคชัน](README.md#app)
- สร้างเกมขึ้นใหม่และเปรียบเทียบไฟล์ไบนารีที่ได้กับต้นฉบับ — [เกม](README.md#game) · [กรณีศึกษาด้านเกม](https://awesomerea.org/cases/#cases-game)
- วิเคราะห์โค้ดที่คอมไพล์แล้วหรือกู้คืนสัญลักษณ์ — [ไฟล์ไบนารี](README.md#native-binary) · [เอเจนต์และ MCP](README.md#agents-and-mcp)
- ศึกษาเฟิร์มแวร์และการสื่อสารของอุปกรณ์ — [เฟิร์มแวร์](README.md#firmware) · [โพรโทคอล](README.md#protocol)
- เปรียบเทียบวิธีการและผลการประเมิน — [งานวิจัยเชิงเปรียบเทียบ](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) ประเมินความสามารถของเอเจนต์ AI ในการสร้างเว็บไซต์ขึ้นใหม่หลังจากสำรวจเว็บไซต์ผ่านเบราว์เซอร์ ส่วน [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) ประเมินการทำงานทั่วไปในชีวิตประจำวันผ่านเบราว์เซอร์

## การใช้ข้อมูล

- [ดัชนี API](https://awesomerea.org/api/v1/index.json) มีลิงก์ไปยังไฟล์ JSON และ CSV สำหรับแหล่งข้อมูล บทความ หมวดหมู่ และโครงการที่รอการตรวจสอบ
- [catalog.json](https://awesomerea.org/catalog.json) รวมรายการที่ผ่านการคัดเลือกแล้ว ติดตามรายการใหม่และการเปลี่ยนแปลงได้ผ่าน [JSON Feed](https://awesomerea.org/feed.json)
- [llms.txt](https://awesomerea.org/llms.txt) เป็นแผนผังเว็บไซต์สำหรับโมเดลภาษา ส่วน [llms-full.txt](https://awesomerea.org/llms-full.txt) รวมรายการไว้ในไฟล์ Markdown เดียว ดาวน์โหลดข้อมูลในรูปแบบ Parquet และ JSONL ได้จาก [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA)
- [ข้อกำหนดรูปแบบข้อมูล](data/README.md) อธิบายความหมายของแต่ละฟิลด์ ค่าที่ใช้ได้ และเกณฑ์การตรวจสอบ

## การมีส่วนร่วม

อ่าน[คู่มือผู้ร่วมพัฒนา](CONTRIBUTING.md)แล้วเลือกแบบฟอร์มที่ตรงกับงาน หากใช้เอเจนต์ช่วยเขียนโค้ด โปรดอ่าน [AGENTS.md](AGENTS.md) และ[คู่มือการส่ง pull request](docs/agent-contributing.md) ด้วย

[เสนอแหล่งข้อมูล](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [แนะนำบทความวิจัย](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [แก้ไขคำแปล](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [แจ้งข้อมูลที่ล้าสมัย](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## เกี่ยวกับคอลเลกชันนี้

ชื่อคอลเลกชันมาจาก [REA](https://github.com/morluto/rea) (Reverse Engineer Anything) ซึ่งเป็นโครงการแยกต่างหากที่มีส่วนติดต่อแบบบรรทัดคำสั่งและเซิร์ฟเวอร์ MCP ป้ายกำกับ REA ในรายการหมายถึงโครงการดังกล่าว

คำอธิบายและโค้ดที่จัดทำขึ้นสำหรับคอลเลกชันนี้ใช้สัญญาอนุญาต [MIT](LICENSE) แต่ละโครงการที่เชื่อมโยงมีสัญญาอนุญาตของตนเอง

เมื่อต้องการอ้างอิงทั้งคอลเลกชัน ให้ใช้ [CITATION.cff](CITATION.cff) หากอ้างอิงเครื่องมือหรือบทความ ให้ระบุแหล่งที่มาต้นฉบับ สำหรับสถิติจากการสแกนอัตโนมัติ ให้ระบุรหัสคอมมิตหรือวันที่เก็บข้อมูลด้วย

[วิธีเก็บข้อมูล](docs/source-scan.md) · [สถานะการบิลด์](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [กลับไปด้านบน](#readme)
