# Zero-Token-AST-Compressor

A lightweight, zero-dependency command-line utility designed to extract and compress full codebase architectures into dense, token-saving structural API maps.

Instead of wasting your local LLM's small context window by feeding it full raw code files, this tool extracts only imports, classes, functions, structs, and methods—**reducing codebase sizes by 90% to 95%** while retaining all key context needed for code generation and refactoring.

---

## 🔒 Privacy & Safety

1.  **100% Offline:** Runs entirely locally (no APIs, no cloud transfers).
2.  **No Leaks:** The `.gitignore` is pre-configured to block code search databases, credentials, and output text summaries from being checked into git.
3.  **Zero Dependencies:** Runs on standard vanilla Python libraries (no `pip install` required, making it secure and fast).

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**

### 2. Run Automated Verification Tests
Verify structural extraction across Python, JavaScript, and Rust files:
```bash
python test_compressor.py
```

---

## 🛠️ Usage

To generate a structural summary of any codebase directory:
```bash
python ast_compressor.py <codebase_directory_path> [output_summary_file]
```
*(If `output_summary_file` is omitted, the results will save to `codebase_summary.txt` in the current folder).*

### Output Example
If run on a codebase, the tool outputs a dense tree-like structure:
```text
=== CODEBASE SUMMARIZED FOR LLM ===
Directory Root: my-project
Generated at: 2026-07-22 10:00:00
========================================

--- File: src/main.rs ---
  [mod] pub mod parser;
  [struct] SystemSpecs
  [fn] get_specs(verbose: bool) -> SystemSpecs

--- File: src/db.py ---
  [imp] import os
  [class] DatabaseConnection
  [fn] query(sql: str) -> list
  [fn] main_runner()

=== Summary ===
Total files found: 6
Files structurally parsed: 2
```

---

## 💡 Prompt Engineering Tip
Prepend the output `codebase_summary.txt` file to your LLM system prompt to let the model understand the exact files, exports, and functions available across your entire project instantly:

```text
[System Instruction: You are helping refactor this codebase. Here is the structural API map of the repository:
{PASTE_OUTPUT_CONTENT_HERE}
]
```

## License & Trademarks

Copyright © 2026 **Coraje187** / **Genesis Grid Labs** ([genesisgridlabs.com](https://genesisgridlabs.com))

This project is open-source software licensed under the [Apache License 2.0](LICENSE).

**"Zero Token AST Compressor"** and **"Genesis Grid Labs"** are project names and marks owned by Coraje187 / Genesis Grid Labs. You are free to fork, modify, and redistribute the source code under the terms of the Apache-2.0 license, provided you retain the NOTICE file and do not use the Genesis Grid names, logos, or branding to endorse or represent derivative forks without prior written permission.
