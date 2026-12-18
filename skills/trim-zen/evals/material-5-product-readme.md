# OfficeKit

## 工作方式

- DOCX、XLSX 和 PPTX 统一通过 OfficeKit C#/.NET WASM 读写；包内没有第二套 JavaScript Office writer 或静默 fallback。
- 它不是一个必须记住子命令的传统 CLI。Agent 会读取 Skill 并决定具体操作。
- 无法安全修改的内容会原样保留或明确拒绝修改，不会为了“看起来成功”而破坏原文件。
- PDF 默认通过 MuPDF.js 处理。qpdf、OCR、签名和合规检查不会静默下载。
