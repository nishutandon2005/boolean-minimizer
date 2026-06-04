# Boolean Expression Minimizer + Verilog Generator

A Python CLI tool that takes any Boolean expression as input and outputs:
- Truth Table
- K-Map (for ≤ 4 variables)
- Quine-McCluskey step-by-step simplification
- Minimized DNF / SOP / CNF forms
- Auto-generated Verilog `.v` file

---

## Features

- Supports any number of variables
- Multiple input syntaxes (AND/OR/NOT, `*`/`+`/`'`, `&`/`|`/`~`)
- K-Map display for 2, 3, and 4 variables
- Quine-McCluskey algorithm with grouping steps shown
- Detects Tautology and Contradiction
- Generates clean Verilog `module` with `assign` statement
- Saves `.v` file to a specified output folder

---

## Project Structure

```
boolean-minimizer/
│
├── boolean_minimizer.py      ← Main Python script
         
├── README.md                 ← This file

```

---

## Requirements

- Python 3.8+
- SymPy library

---

## Installation

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/boolean-minimizer.git
cd boolean-minimizer

# 2. Install dependency
pip install sympy
```

---

## Usage

### Interactive Mode
```bash
python boolean_minimizer.py
```
Then type your expression when prompted:
```
Enter expression (q=quit): A*B + A'*B
```

### Direct Mode (pass expression as argument)
```bash
python boolean_minimizer.py "A*B + A'*B"
```

---

## Input Syntax Guide

| Operation | Accepted Forms                    |
|-----------|-----------------------------------|
| AND       | `A AND B` \| `A*B` \| `A & B`    |
| OR        | `A OR B`  \| `A+B` \| `A \| B`   |
| NOT       | `NOT A`   \| `A'`  \| `~A`       |
| XOR       | `A XOR B` \| `A ^ B`             |
| NAND      | `A NAND B`                        |
| NOR       | `A NOR B`                         |

> ⚠️ **Important:** Implicit AND does NOT work. Write `~A*B` not `~AB`

---

## Example

**Input:**
```
A*B*C + A*B*C' + A*B'*C + A'*B*C
```

**Output:**
```
STEP 1 — INPUT
  Expression : A*B*C + A*B*C' + A*B'*C + A'*B*C
  Variables  : A, B, C  (3 vars)

STEP 2 — TRUTH TABLE
   A    B    C   │ OUT
  ───────────────────
   0    0    0   │  0
   0    0    1   │  0
   0    1    0   │  0
   0    1    1   │  1
   1    0    0   │  0
   1    0    1   │  1
   1    1    0   │  1
   1    1    1   │  1
  Minterms: [3, 5, 6, 7]

STEP 3 — K-MAP (3 variables)
...

STEP 4 — QUINE-McCLUSKEY GROUPING
...

STEP 5 — FINAL RESULT
  Simplified (DNF) : A*B | A*C | B*C
  SOP (QM result)  : A*B | A*C | B*C
  CNF              : ...

STEP 6 — VERILOG FILE
  ✓ File saved: verilog_output/my_module.v
```

**Generated Verilog (`my_module.v`):**
```verilog
// ──────────────────────────────────────────────────
// Boolean Minimizer — Auto Generated Verilog
// Original  : A*B*C + A*B*C' + A*B'*C + A'*B*C
// Simplified: A*B | A*C | B*C
// ──────────────────────────────────────────────────

module my_module (
    input  wire A,
    input  wire B,
    input  wire C,
    output wire F
);

    assign F = A & B | A & C | B & C;

endmodule
```

---

## Flow Diagram

```
User Input
    │
    ▼
Preprocess Expression
(A' → ~A, AND→&, OR→|, *→&, +→|)
    │
    ▼
Extract Variables + SymPy Parse
    │
    ▼
Generate Truth Table
(2ⁿ combinations → minterms / maxterms)
    │
    ▼
n ≤ 4? ──YES──→ Print K-Map
    │
    ▼
Quine-McCluskey Algorithm
(Group → Merge → Prime Implicants)
    │
    ▼
SymPy Simplification
(DNF / SOP / CNF)
    │
    ▼
Generate + Save Verilog File
```

---

## Technologies Used

| Tool | Purpose |
|------|---------|
| Python 3 | Core language |
| SymPy | Boolean simplification (SOPform, to_dnf, to_cnf) |
| Quine-McCluskey | Manual implementation for step-by-step output |
| Verilog | HDL output for digital design tools |

---

## Compatible With

Generated `.v` files can be opened in:
- **Vivado** (Xilinx)
- **Quartus** (Intel/Altera)
- **ModelSim**
- **EDAPlayground** (online)
- Any standard Verilog simulator

---

## License

MIT License — free to use, modify, and distribute.

---

