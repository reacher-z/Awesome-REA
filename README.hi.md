<h1 align="center"><a href="https://awesomerea.org/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/brand/readme-banner-dark.svg"><img src="assets/brand/readme-banner-light.svg" alt="Awesome Reverse Engineering Anything" width="960"></picture></a></h1>

वेबसाइट, गेम, ऐप, नेटिव बाइनरी, फ़र्मवेयर और संचार प्रोटोकॉल की रिवर्स इंजीनियरिंग से जुड़े टूल, केस स्टडी और शोधपत्रों का संग्रह।

[English](README.md) · [简体中文](README.zh-CN.md) · **हिन्दी**

[साइट पर खोजें](https://awesomerea.org/) · [संसाधन](https://awesomerea.org/resources/) · [केस स्टडी](https://awesomerea.org/cases/) · [शोधपत्र](https://awesomerea.org/papers/) · [API](https://awesomerea.org/api/)

<details>
<summary>अन्य भाषाओं में मार्गदर्शिकाएँ</summary>

[العربية](README.ar.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **हिन्दी** · [Bahasa Indonesia](README.id.md) · [Italiano](README.it.md) · [한국어](README.ko.md) · [Nederlands](README.nl.md) · [Polski](README.pl.md) · [Русский](README.ru.md) · [Svenska](README.sv.md) · [ไทย](README.th.md) · [Українська](README.uk.md) · [Tiếng Việt](README.vi.md) · [繁體中文](README.zh-TW.md)

</details>

GitHub पर [अंग्रेज़ी कैटलॉग](README.md#resources), [केस स्टडी](docs/cases.md) और [शोधपत्रों की सूची](docs/papers.md) देखें। [रिपॉज़िटरी की सूची](docs/repositories/README.md) में वे प्रोजेक्ट हैं जो README फ़ाइलों की स्वचालित जाँच में मिले हैं और जिनकी समीक्षा अभी बाकी है।

संसाधन के नाम पर क्लिक करने से मूल स्रोत खुलता है। “Full entry” में ज़रूरी शर्तें, सीमाएँ, संदर्भ और [समीक्षा](https://awesomerea.org/about/) की तारीख़ मिलती है।

## काम के अनुसार खोजें

- वेबसाइट या ऐप का इंटरफ़ेस समझें — [वेबसाइट](README.md#website) · [ऐप](README.md#app)
- गेम को फिर से बनाएँ और तैयार बाइनरी की तुलना मूल फ़ाइल से करें — [गेम](README.md#game) · [गेम की केस स्टडी](https://awesomerea.org/cases/#cases-game)
- कंपाइल किए गए कोड का विश्लेषण करें या सिंबल पुनः प्राप्त करें — [नेटिव बाइनरी](README.md#native-binary) · [एजेंट और MCP](README.md#agents-and-mcp)
- डिवाइस के फ़र्मवेयर और संचार का अध्ययन करें — [फ़र्मवेयर](README.md#firmware) · [प्रोटोकॉल](README.md#protocol)
- तरीकों और मूल्यांकन के नतीजों की तुलना करें — [तुलनात्मक अध्ययन](https://awesomerea.org/survey/#comparative-studies)

[WebsiteBench](https://github.com/TIGER-AI-Lab/WebsiteBench) जाँचता है कि AI एजेंट ब्राउज़र में किसी वेबसाइट को देखने के बाद उसे कितनी अच्छी तरह दोबारा बना सकते हैं। [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) ब्राउज़र में रोज़मर्रा के काम करने की उनकी क्षमता का आकलन करता है।

## डेटा का उपयोग

- [API सूची](https://awesomerea.org/api/v1/index.json) से संसाधनों, शोधपत्रों, श्रेणियों और समीक्षा की प्रतीक्षा कर रहे प्रोजेक्ट का डेटा JSON और CSV में डाउनलोड करें।
- [catalog.json](https://awesomerea.org/catalog.json) में चुने हुए संसाधन हैं। नई प्रविष्टियों और बदलावों के लिए [JSON Feed](https://awesomerea.org/feed.json) देखें।
- [llms.txt](https://awesomerea.org/llms.txt) में भाषा मॉडलों के लिए साइट का नक्शा है। [llms-full.txt](https://awesomerea.org/llms-full.txt) में चुनी हुई प्रविष्टियाँ एक Markdown फ़ाइल में हैं। [Hugging Face](https://huggingface.co/datasets/TIGER-Lab/AwesomeREA) पर डेटा Parquet और JSONL में उपलब्ध है।
- [कैटलॉग के प्रारूप](data/README.md) में हर फ़ील्ड, उसके मान्य मान और समीक्षा के मानदंड दिए गए हैं।

## योगदान कैसे दें

[योगदान की मार्गदर्शिका](CONTRIBUTING.md) पढ़कर उपयुक्त फ़ॉर्म चुनें। कोडिंग एजेंट का इस्तेमाल करते समय [AGENTS.md](AGENTS.md) और [पुल रिक्वेस्ट भेजने की मार्गदर्शिका](docs/agent-contributing.md) भी देखें।

[संसाधन सुझाएँ](https://github.com/reacher-z/Awesome-REA/issues/new?template=resource.yml) · [शोधपत्र सुझाएँ](https://github.com/reacher-z/Awesome-REA/issues/new?template=paper.yml) · [अनुवाद सुधारें](https://github.com/reacher-z/Awesome-REA/issues/new?template=translation.yml) · [पुरानी जानकारी की सूचना दें](https://github.com/reacher-z/Awesome-REA/issues/new?template=broken-resource.yml)

## संग्रह के बारे में

संग्रह का नाम [REA](https://github.com/morluto/rea) (Reverse Engineer Anything) से आया है। यह एक अलग प्रोजेक्ट है जो कमांड लाइन इंटरफ़ेस और MCP सर्वर देता है। कैटलॉग में REA के लेबल इसी प्रोजेक्ट को दर्शाते हैं।

संग्रह के मूल विवरण और कोड पर [MIT](LICENSE) लाइसेंस लागू होता है। हर लिंक किए गए प्रोजेक्ट का अपना लाइसेंस है।

संग्रह का संदर्भ देने के लिए [CITATION.cff](CITATION.cff) का उपयोग करें। टूल और शोधपत्रों के लिए मूल स्रोत का उल्लेख करें। स्वचालित गिनती के आँकड़ों के साथ कमिट आईडी या डेटा संग्रह की तारीख़ दें।

[स्कैन की विधि](docs/source-scan.md) · [बिल्ड की स्थिति](https://github.com/reacher-z/Awesome-REA/actions/workflows/validate.yml) · [ऊपर जाएँ](#readme)
