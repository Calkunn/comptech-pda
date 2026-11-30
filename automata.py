from dataclasses import dataclass

OPERATORS = set("+-*/^")
SYMBOLS = OPERATORS | {"(", ")"}

@dataclass
class Token:
    type: str
    lexeme: str
    position: int

# 1. LEXER MANUAL (Tanpa regex & tanpa eval)
def tokenize(expr: str) -> list[Token]:
    tokens = []
    i, n = 0, len(expr)

    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isalpha() or ch == "_":          # Variabel -> "id"
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(Token("id", expr[start:i], start))
        elif ch.isdigit():                        # Angka -> "id"
            start = i
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                i += 1
            lexeme = expr[start:i]
            if lexeme.count(".") > 1 or lexeme.endswith("."):
                raise ValueError(f"Angka tidak valid: {lexeme}")
            tokens.append(Token("id", lexeme, start))
        elif ch in SYMBOLS:                       # Operator & kurung
            tokens.append(Token(ch, ch, i))
            i += 1
        else:
            raise ValueError(f"Karakter tidak dikenal: '{ch}'")

    return tokens

# 2. VALIDATOR PDA INFIX (State: q0, q1, q_acc | Stack: Z0, P)
def validate_infix(expr: str) -> bool:
    try:
        tokens = tokenize(expr)
    except ValueError:
        return False

    state = "q0"
    stack = ["Z0"]

    for tok in tokens:
        t = tok.type
        if state == "q0":
            if t == "(":
                stack.append("P")                 # Push P saat '('
            elif t == "id":
                state = "q1"                      # Baca operand -> tunggu operator
            else:
                return False
        elif state == "q1":
            if t == ")":
                if stack[-1] != "P":
                    return False
                stack.pop()                       # Pop P saat ')'
            elif t in OPERATORS:
                state = "q0"                      # Baca operator -> tunggu operand
            else:
                return False

    # Diterima jika input habis di q1 dan stack kembali ke ['Z0']
    if state == "q1" and stack == ["Z0"]:
        state = "q_acc"
        return True
    return False

# 3. VALIDATOR PDA POSTFIX (Stack: Z0, E)
def validate_postfix(expr: str) -> bool:
    try:
        tokens = tokenize(expr)
    except ValueError:
        return False

    stack = ["Z0"]

    for tok in tokens:
        t = tok.type
        if t == "id":
            stack.append("E")                     # Push E per operand
        elif t in OPERATORS:
            if len(stack) < 3:                    # Minimal harus ada Z0 + dua E
                return False
            stack.pop()                           # Pop 2 operand (E)
            stack.pop()
            stack.append("E")                     # Push 1 hasil (E)
        else:
            return False                          # Kurung tidak valid di Postfix

    # Diterima jika seluruh operand tereduksi menjadi satu E di atas Z0
    return stack == ["Z0", "E"]

# 4. PENGUJIAN KEDUA NOTASI SEKALIGUS
def validate_both(expr: str) -> dict:
    return {
        "expression": expr,
        "infix": validate_infix(expr),
        "postfix": validate_postfix(expr),
    }

# --- Contoh Menjalankan Program ---
if __name__ == "__main__":
    uji_ekspresi = ["(a + b) * c", "a b + c *", "a + * b", "((a + 12.5)"]
    for teks in uji_ekspresi:
        print(validate_both(teks))
