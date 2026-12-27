# Ek Chakkar (One Trip) MVP — Monorepo

> **EY Techathon 7.0 (Problem Statement 3: AI for Every Citizen)**  
> Voice-First Public Service Navigator delivering Zero-Hallucination Guidance, Citation Receipts, and 1-Page Case Files.

---

## 🏗️ Repository Architecture

```text
ek-chakkar-mvp/
├── apps/
│   └── web/                   # 🖥️ Engineer 4 & 1: Streamlit/Next.js Black Screen UI & Judge Panel
├── packages/
│   ├── engine/                # ⚙️ Engineer 2: 6-step state machine, verifier.py & pack.json
│   └── backend/               # 🗄️ Engineer 3: Structured LLM extraction prompts & telemetry
├── tests/
│   └── benchmarks/            # 📊 Engineer 4: 15-scenario automated benchmark test suite
└── README.md
```

---

## 🚀 Quick Start

1. **Install Dependencies:**
   ```bash
   pip install streamlit
   ```

2. **Run Benchmark Test Suite:**
   ```bash
   python3 tests/benchmarks/benchmark_harness.py
   ```

3. **Launch Prototype & Telemetry Dashboard:**
   ```bash
   streamlit run apps/web/app.py
   ```

---

## 🛡️ Core Verification Principles
1. **No Proof, No Answer:** Every factual response must match a character-by-character string in `packages/engine/pack.json`.
2. **Black-Screen Voice Flow:** Complete 6-step journey executed without reliance on visual elements.
3. **1-Page Case File:** Outputs explicit missing documents and questions for the government officer.
