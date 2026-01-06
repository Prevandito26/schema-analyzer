# Schema Analyzer  
## Project 1 – Schema Intelligence (Phase 1)

Schema Analyzer adalah **core engine** dari AI Query Platform yang bertugas
untuk **membaca, memahami, dan memformalkan struktur skema data**  
(database, view, atau SQL report) menjadi **Schema Intelligence Contract (JSON)**.

> ⚠️ Phase 1 **BELUM** melibatkan user query, SQL execution, atau visualisasi.

---

## 🎯 Tujuan Phase 1

Phase 1 bertujuan untuk:

- Membaca **metadata schema** (table, column, relation)
- Melakukan **normalisasi & klasifikasi awal** (rule-based)
- Menggunakan **LLM lokal** untuk *semantic enrichment*
- Menghasilkan **Schema Intelligence Contract v1**
- Menyediakan **read-only internal API** untuk Project 2 & 3

---

## 🚫 Batasan Phase 1 (PENTING)

Phase 1 **TIDAK** melakukan:

- Natural language query dari user
- SQL execution / data scanning
- Query planning
- Chart, dashboard, atau UI
- Auth & multi-user logic

> Phase 1 = **otak + kamus**, bukan eksekutor.

---

## 🧠 Konsep Arsitektur

Database Schema
↓
Schema Loader (Python, deterministic)
↓
Schema Normalizer (rules & heuristics)
↓
Prompt Builder
↓
Local LLM (LM Studio API)
↓
Post-Processor & Validator
↓
Schema Intelligence Contract (JSON)


LLM **hanya membantu interpretasi**, bukan pengambil keputusan utama.

---

## 📦 Output Utama

Artefak utama Phase 1 adalah:
SchemaIntelligenceContract_v1.json


Kontrak ini:
- Stabil
- Versioned
- LLM-agnostic
- Digunakan langsung oleh Project 2 & Project 3

---

## 📂 Struktur Folder (Planned)

schema_analyzer/
├── core/ # pipeline utama
├── rules/ # rule-based logic
├── models/ # dataclass & contract model
├── api/ # read-only internal API
├── storage/ # file-based persistence
├── utils/ # helper utilities
├── main.py # entrypoint
└── README.md

> Implementasi dilakukan bertahap, **tidak sekaligus**.

---

## 🤖 Model & Tools

- **Python** sebagai orchestrator utama
- **LM Studio** sebagai local LLM API
- **bge-reranker-v2-m3** untuk semantic similarity (opsional)
- Tidak bergantung pada cloud API

---

## 🧩 Hubungan dengan Project Lain
Project 1 (Schema Analyzer)
│
▼
Project 2 (Reasoning & Query Planner)
│
▼
Project 3 (Formatter & Visualization)


Project 1 **tidak pernah langsung berinteraksi dengan user**.

---

## 📌 Status

- [x] Arsitektur disepakati
- [x] Output Contract didefinisikan
- [ ] Skeleton module
- [ ] Schema loader implementation
- [ ] LLM prompt design
- [ ] Contract validation

---

## 📖 Catatan

File ini akan berkembang seiring bertambahnya phase,
namun **prinsip dan batasan Phase 1 tidak akan diubah**.

Jika terjadi perubahan besar, versi kontrak akan dinaikkan.

---
