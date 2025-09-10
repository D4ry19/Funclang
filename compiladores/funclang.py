import re
import math

# Tabla de funciones definidas
funciones = {}

# Tokenización
def tokenize(linea):
    token_spec = [
        ('FUNC', r'func'),
        ('PRINT', r'print'),
        ('ID', r'[a-zA-Z_]\w*'),
        ('NUMBER', r'\d+'),
        ('OP', r'[\+\-\*/\^]'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('COMMA', r','),
        ('EQUAL', r'='),
        ('SEMICOLON', r';'),
        ('SKIP', r'[ \t]+'),
        ('UNKNOWN', r'.')
    ]
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_spec)
    tokens = []
    for mo in re.finditer(tok_regex, linea):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'SKIP':
            continue
        elif kind == 'UNKNOWN':
            raise SyntaxError(f"Símbolo desconocido: '{value}'")
        else:
            tokens.append((kind, value))
    return tokens

# Evaluador de expresiones
def eval_expr(expr, variables):
    expr = expr.replace('^', '**')
    for var in variables:
        expr = re.sub(r'\b' + var + r'\b', str(variables[var]), expr)
    try:
        result = eval(expr)
        if isinstance(result, float) and result.is_integer():
            return int(result)
        return result
    except ZeroDivisionError:
        raise ValueError("Error: división por cero")
    except Exception:
        raise ValueError("Error: expresión inválida")

# Procesador de líneas
def procesar_linea(linea):
    tokens = tokenize(linea)
    if not tokens:
        return

    if tokens[0][0] == 'FUNC':
        # Definición de función
        try:
            nombre = tokens[1][1]
            if tokens[2][0] != 'LPAREN':
                raise SyntaxError("Error de sintaxis en definición de función")
            i = 3
            params = []
            while tokens[i][0] != 'RPAREN':
                if tokens[i][0] == 'ID':
                    params.append(tokens[i][1])
                elif tokens[i][0] != 'COMMA':
                    raise SyntaxError("Error en parámetros")
                i += 1
            if tokens[i+1][0] != 'EQUAL':
                raise SyntaxError("Falta '=' en definición")
            expr_tokens = tokens[i+2:-1]
            expr = ''.join(t[1] for t in expr_tokens)
            funciones[nombre] = (params, expr)
        except Exception as e:
            print(f"Error: función mal definida '{linea.strip()}'")

    elif tokens[0][0] == 'PRINT':
        # Llamada a función
        try:
            if tokens[1][0] != 'ID':
                raise SyntaxError("Error en print")
            nombre = tokens[1][1]
            if nombre not in funciones:
                print(f"Error: función no definida '{nombre}'")
                return
            if tokens[2][0] != 'LPAREN':
                raise SyntaxError("Falta '(' en llamada")
            args = []
            i = 3
            arg_expr = ''
            paren_count = 1
            while i < len(tokens):
                if tokens[i][0] == 'LPAREN':
                    paren_count += 1
                elif tokens[i][0] == 'RPAREN':
                    paren_count -= 1
                if paren_count == 0:
                    arg_expr += tokens[i][1]
                    break
                arg_expr += tokens[i][1]
                i += 1
            arg_list = split_args(arg_expr[:-1])
            params, expr = funciones[nombre]
            if len(arg_list) != len(params):
                print(f"Error: número incorrecto de parámetros en {nombre} (esperado {len(params)}, recibido {len(arg_list)})")
                return
            valores = {}
            for p, a in zip(params, arg_list):
                if '(' in a:
                    # llamada anidada
                    sub_line = f"print {a};"
                    resultado = capturar_salida(sub_line)
                    valores[p] = resultado
                else:
                    valores[p] = eval_expr(a, {})
            resultado = eval_expr(expr, valores)
            print(resultado)
        except Exception as e:
            print(str(e))

def split_args(arg_str):
    args = []
    depth = 0
    current = ''
    for c in arg_str:
        if c == ',' and depth == 0:
            args.append(current)
            current = ''
        else:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
            current += c
    if current:
        args.append(current)
    return args

def capturar_salida(linea):
    import io
    import sys
    old_stdout = sys.stdout
    sys.stdout = mystdout = io.StringIO()
    procesar_linea(linea)
    sys.stdout = old_stdout
    return int(mystdout.getvalue().strip())

# Ejecutar archivo
def ejecutar_archivo(nombre):
    with open(nombre, 'r') as f:
        for linea in f:
            if linea.strip():
                procesar_linea(linea.strip())

# Ejecutar
ejecutar_archivo('codigo.txt')