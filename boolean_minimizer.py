#!/usr/bin/env python3
"""
Boolean Minimizer: Preprocessing → Truth Table → K-Map (≤4 vars) → QM Method
Usage: python3 boolean_minimizer.py "A*B + A*B' + A'*B"
       python3 boolean_minimizer.py   (interactive)
"""
import re, sys, itertools
from sympy.logic.boolalg import (to_dnf, to_cnf, SOPform, POSform,
    simplify_logic, And, Or, Not, Xor, Nand, Nor, BooleanTrue, BooleanFalse)
from sympy.logic.inference import satisfiable
from sympy import Symbol

# ── ANSI ─────────────────────────────────────────────────
B="\033[1m"; D="\033[2m"; CY="\033[96m"; GR="\033[92m"
YL="\033[93m"; RD="\033[91m"; BL="\033[94m"; R="\033[0m"
def b(s): return f"{B}{s}{R}"
def c(s): return f"{CY}{s}{R}"
def g(s): return f"{GR}{s}{R}"
def y(s): return f"{YL}{s}{R}"
def r(s): return f"{RD}{s}{R}"
def d(s): return f"{D}{s}{R}"

# ── Preprocess ────────────────────────────────────────────
def pre(expr):
    expr = re.sub(r"([A-Za-z_]\w*)'", r"~\1", expr)
    for pat,rep in [('NAND','Nand'),('NOR','Nor'),('XOR','^'),('AND','&'),('OR','|'),('NOT','~')]:
        expr = re.sub(rf'\b{pat}\b', rep, expr, flags=re.IGNORECASE)
    return expr.replace('*',' & ').replace('+',' | ')

def get_vars(expr):
    skip = {'and','or','not','nand','nor','xor','Nand','Nor','true','false','True','False'}
    seen = []
    for v in re.findall(r'\b[A-Za-z_]\w*\b', expr):
        if v not in skip and v not in seen: seen.append(v)
    return sorted(seen)

# ── Parse & minimize ──────────────────────────────────────
def solve(raw):
    proc = pre(raw)
    vnames = get_vars(proc)
    if not vnames: raise ValueError("No variables found")
    syms = {n: Symbol(n) for n in vnames}
    try:
        obj = eval(proc, {"__builtins__":{}}, {**syms,'Nand':Nand,'Nor':Nor,
              'And':And,'Or':Or,'Not':Not,'True':True,'False':False})
    except Exception as e:
        raise SyntaxError(f"Parse error: {e}\nProcessed: {proc}")

    sv = [syms[n] for n in vnames]
    n  = len(sv)
    sat = satisfiable(obj)
    contra = sat is False
    taut   = False if contra else (satisfiable(~obj) is False)

    mins, maxs, rows = [], [], []
    for combo in itertools.product([0,1], repeat=n):
        val = dict(zip(sv, combo))
        out = int(bool(obj.subs(val)))
        idx = int(''.join(map(str,combo)),2)
        rows.append((*combo, out))
        (mins if out else maxs).append(idx)

    simp = simplify_logic(obj, form='dnf')
    sop  = SOPform(sv, mins) if mins else BooleanFalse()
    cnf  = to_cnf(obj, simplify=True)

    return dict(raw=raw, vars=vnames, sv=sv, n=n, obj=obj,
                simp=simp, sop=sop, cnf=cnf,
                mins=mins, maxs=maxs, rows=rows,
                taut=taut, contra=contra)

# ── Truth Table ───────────────────────────────────────────
def print_truth(res):
    vnames, rows = res['vars'], res['rows']
    n = res['n']
    print(f"\n{b('STEP 2 — TRUTH TABLE')}")
    hdr = "  "+"".join(f" {v:^3}" for v in vnames)+"  │ OUT"
    print(c(hdr))
    print("  "+"─"*(4*n+7))
    for row in rows:
        ins, out = row[:-1], row[-1]
        cols = "  "+"".join(f" {x:^3}" for x in ins)
        print(cols + "  │ " + (g(b(" 1 ")) if out else d(r(" 0 "))))
    print(f"\n  Minterms: {g(str(res['mins']))}   Maxterms: {r(str(res['maxs']))}")

# ── K-Map ─────────────────────────────────────────────────
GRAY = [0,1,3,2]          # 2-bit gray code
GRAY4 = [0,1,3,2,4,5,7,6] # 4-bit gray code rows

def kmap_2var(res):
    # 1 row-var (A), 1 col-var (B) → 2x2
    A,B = res['vars']
    rows_l = [A+"=0", A+"=1"]
    cols_l = [B+"=0", B+"=1"]
    grid = {}
    for combo,out in [(r[:-1],r[-1]) for r in res['rows']]:
        grid[(combo[0],combo[1])] = out
    print(f"\n{b('STEP 3 — K-MAP (2 variables)')}")
    print(f"  {'':8}", end="")
    for cl in cols_l: print(f"  {cl:^6}", end="")
    print()
    for ri,av in enumerate([0,1]):
        print(f"  {rows_l[ri]:8}", end="")
        for bv in [0,1]: print(f"  {grid[(av,bv)]:^6}", end="")
        print()

def kmap_3var(res):
    # rows: A (gray 0,1), cols: BC (gray 00,01,11,10)
    A,B,C = res['vars']
    col_labels = ["00","01","11","10"]
    bc_gray = [(0,0),(0,1),(1,1),(1,0)]
    grid = {}
    for r2 in res['rows']:
        grid[r2[:3]] = r2[3]
    print(f"\n{b('STEP 3 — K-MAP (3 variables)')}")
    print(f"  {A}\\{B}{C}  ", end="")
    for cl in col_labels: print(f"  {cl:^4}", end="")
    print()
    for av in [0,1]:
        print(f"  {av:^8}", end="")
        for bv,cv in bc_gray:
            print(f"  {grid.get((av,bv,cv),'-'):^4}", end="")
        print()

def kmap_4var(res):
    # rows: AB gray, cols: CD gray
    A,B,C,D = res['vars']
    ab_gray = [(0,0),(0,1),(1,1),(1,0)]
    cd_gray = [(0,0),(0,1),(1,1),(1,0)]
    ab_lbl  = ["00","01","11","10"]
    cd_lbl  = ["00","01","11","10"]
    grid = {}
    for r2 in res['rows']:
        grid[r2[:4]] = r2[4]
    print(f"\n{b('STEP 3 — K-MAP (4 variables)')}")
    print(f"  {A}{B}\\{C}{D}  ", end="")
    for cl in cd_lbl: print(f"  {cl:^4}", end="")
    print()
    for (av,bv),rl in zip(ab_gray,ab_lbl):
        print(f"  {rl:^8}", end="")
        for cv,dv in cd_gray:
            print(f"  {grid.get((av,bv,cv,dv),'-'):^4}", end="")
        print()

def print_kmap(res):
    n = res['n']
    if   n==2: kmap_2var(res)
    elif n==3: kmap_3var(res)
    elif n==4: kmap_4var(res)

# ── Quine-McCluskey ───────────────────────────────────────
def ones_count(x): return bin(x).count('1')
def can_merge(a,b):
    diff = [i for i in range(len(a)) if a[i]!=b[i] and a[i]!='-' and b[i]!='-']
    if len(diff)!=1: return False
    merged = list(a); merged[diff[0]]='-'
    return tuple(merged)

def qm(mins, n, vnames):
    if not mins: return []
    terms = [tuple(int(b2) for b2 in format(m,f'0{n}b')) for m in mins]
    prime_implicants = []
    current = terms[:]
    step = 1
    print(f"\n{b('STEP 4 — QUINE-McCLUSKEY GROUPING')}")
    while True:
        groups = {}
        for t in current:
            k = sum(x for x in t if x!='-')
            groups.setdefault(k,[]).append(t)
        merged, used = [], set()
        for k in sorted(groups):
            if k+1 in groups:
                for a in groups[k]:
                    for b2 in groups[k+1]:
                        m = can_merge(a,b2)
                        if m:
                            merged.append(m)
                            used.add(a); used.add(b2)
        for t in current:
            if t not in used:
                prime_implicants.append(t)
        # print grouping step
        for k in sorted(groups):
            for t in groups[k]:
                lbl = ''.join(str(x) for x in t)
                mrk = '' if t in used else ' ✓ PI'
                print(f"  Group {k}: {lbl}{mrk}")
        if not merged: break
        current = list(dict.fromkeys(merged))
        step += 1
        print(f"  {'─'*28} merge #{step}")

    print(f"\n{b('  Prime Implicants:')}")
    results = []
    for pi in prime_implicants:
        term_str = ''.join(
            f"~{vnames[i]}" if pi[i]==0 else vnames[i] if pi[i]==1 else ""
            for i in range(n))
        lbl = ''.join(str(x) for x in pi)
        print(f"    {c(lbl)}  →  {g(term_str or '1')}")
        results.append(term_str or '1')
    return results

# ── Verilog Generator ─────────────────────────────────────
def sympy_to_verilog(expr, vnames):
    """Convert SymPy Boolean expression → Verilog assign RHS."""
    from sympy.logic.boolalg import And, Or, Not, BooleanTrue, BooleanFalse
    from sympy import Symbol

    if isinstance(expr, BooleanTrue):  return "1'b1"
    if isinstance(expr, BooleanFalse): return "1'b0"
    if isinstance(expr, Symbol):       return str(expr)

    if isinstance(expr, Not):
        arg = sympy_to_verilog(expr.args[0], vnames)
        # wrap in parens only if compound
        if isinstance(expr.args[0], (And, Or)):
            return f"~({arg})"
        return f"~{arg}"

    if isinstance(expr, And):
        parts = [sympy_to_verilog(a, vnames) for a in expr.args]
        # wrap OR sub-terms
        wrapped = []
        for a, p in zip(expr.args, parts):
            wrapped.append(f"({p})" if isinstance(a, Or) else p)
        return " & ".join(wrapped)

    if isinstance(expr, Or):
        parts = [sympy_to_verilog(a, vnames) for a in expr.args]
        return " | ".join(parts)

    return str(expr)

def gen_verilog(res, module_name="bool_min"):
    vnames = res['vars']
    simp   = res['simp']
    ports  = vnames + ['F']

    rhs = sympy_to_verilog(simp, vnames)
    if res['taut']:   rhs = "1'b1"
    if res['contra']: rhs = "1'b0"

    # Build truth table comment (max 4 vars)
    tt_lines = []
    if res['n'] <= 4:
        tt_lines.append("// Truth Table:")
        tt_lines.append("// " + "  ".join(f"{v:^3}" for v in vnames) + "  | F")
        tt_lines.append("// " + "─"*(4*res['n']+5))
        for row in res['rows']:
            ins = row[:-1]; out = row[-1]
            tt_lines.append("// " + "  ".join(f"{x:^3}" for x in ins) + f"  | {out}")

    lines = []
    lines.append(f"// {'─'*46}")
    lines.append(f"// Boolean Minimizer — Auto Generated Verilog")
    lines.append(f"// Original  : {res['raw']}")
    lines.append(f"// Simplified: {simp}")
    lines.append(f"// {'─'*46}")
    if tt_lines:
        lines.append("//")
        lines += tt_lines
        lines.append("//")
    lines.append("")
    lines.append(f"module {module_name} (")
    for v in vnames:
        lines.append(f"    input  wire {v},")
    lines.append(f"    output wire F")
    lines.append(");")
    lines.append("")
    lines.append(f"    assign F = {rhs};")
    lines.append("")
    lines.append("endmodule")

    return "\n".join(lines)

def save_verilog(res, module_name="bool_min"):
    import os, sys
    # Try multiple possible paths
    candidates = [
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "verilog folder from code"),
        os.path.join(os.path.expanduser("~"), "Desktop", "verilog folder from code"),
        r"C:\Users\EG2002TU\OneDrive\Desktop\verilog folder from code",
    ]
    out_dir = None
    for c in candidates:
        if os.path.exists(c):
            out_dir = c
            break
    if not out_dir:
        out_dir = candidates[0]
        os.makedirs(out_dir, exist_ok=True)
    fpath = os.path.join(out_dir, f"{module_name}.v")
    code  = gen_verilog(res, module_name)
    try:
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(code)
        return fpath, code
    except Exception as e:
        fpath = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), f"{module_name}.v")
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(gen_verilog(res, module_name))
        print(f"  {YL}Fallback location: {fpath}{R}")
        return fpath, gen_verilog(res, module_name)

# ── Result ────────────────────────────────────────────────
def print_result(res):
    print(f"\n{b('STEP 5 — FINAL RESULT')}")
    print(f"  {'─'*44}")
    print(f"  {b('Simplified (DNF)')} : {g(str(res['simp']))}")
    print(f"  {b('SOP (QM result)')}  : {y(str(res['sop']))}")
    print(f"  {b('CNF')}              : {str(res['cnf'])}")
    if res['taut']:   print(f"\n  {b(g('⊤ TAUTOLOGY — always TRUE'))}")
    if res['contra']: print(f"\n  {b(r('⊥ CONTRADICTION — always FALSE'))}")
    print(f"  {'─'*44}\n")

    # ── Verilog ──
    print(f"{b('STEP 6 — VERILOG FILE')}")
    print(f"  Module name? {d('(Enter ya kuch bhi type karo, default=bool_min): ')}", end="", flush=True)
    try:
        mname = input().strip() or "bool_min"
        mname = re.sub(r'[^a-zA-Z0-9_]', '_', mname)
    except: mname = "bool_min"

    fname, code = save_verilog(res, mname)
    print(f"\n  {g(b(f'✓ File saved: {fname}'))}\n")
    print(f"  {'─'*44}")
    # print code with indented display
    for line in code.split('\n'):
        print(f"  {line}")
    print(f"  {'─'*44}\n")

# ── Main ──────────────────────────────────────────────────
def run(raw):
    print(f"\n{b(c('═'*48))}")
    print(f"{b(c(f'  BOOLEAN MINIMIZER'))}")
    print(f"{b(c('═'*48))}")
    print(f"\n{b('STEP 1 — INPUT')}")
    print(f"  Expression : {c(raw)}")
    res = solve(raw)
    print(f"  Variables  : {c(', '.join(res['vars']))}  ({res['n']} vars)")
    print_truth(res)
    if res['n'] <= 4:
        print_kmap(res)
    else:
        print(f"\n{b('STEP 3 — K-MAP')}  {d('(skipped — >4 variables)')}")
    qm(res['mins'], res['n'], res['vars'])
    print_result(res)

def main():
    while True:
        try:
            print(c(b("\nEnter expression")) + d(" (q=quit): "), end="", flush=True)
            raw = input().strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!"); break
        if raw.lower() in ('q','quit','exit'): print("Bye!"); break
        if not raw: continue
        try: run(raw)
        except Exception as e: print(r(f"  Error: {e}"))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        try: run(" ".join(sys.argv[1:]))
        except Exception as e: print(r(f"Error: {e}")); sys.exit(1)
    else:
        main()
