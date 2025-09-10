import re

functions = {}

def tokenize(code):
    return [t for t in re.findall(r'(func|print|[a-zA-Z_]\w*|\d+\.?\d*|[+\-*/^(),;=]|\S)', code) if t.strip()]

def parse_function(tokens, i):
    # func name(params) = expr;
    name = tokens[i + 1]
    params = []
    i += 3  # skip 'func', name, '('
    while tokens[i] != ')':
        if tokens[i] != ',': params.append(tokens[i])
        i += 1
    i += 2  # skip ')', '='
    expr_start = i
    while tokens[i] != ';': i += 1
    functions[name] = {'params': params, 'expr': tokens[expr_start:i]}
    return i + 1

def evaluate(expr_tokens, args={}):
    expr = ' '.join(expr_tokens).replace('^', '**')
    for param, value in args.items():
        expr = expr.replace(param, str(value))
    
    # Handle function calls
    while re.search(r'[a-zA-Z_]\w*\s*\(', expr):
        match = re.search(r'([a-zA-Z_]\w*)\s*\(([^)]*)\)', expr)
        if match:
            name, args_str = match.groups()
            if name not in functions:
                raise NameError(f"función no definida '{name}'")
            call_args = [eval(arg.strip()) for arg in args_str.split(',') if arg.strip()]
            if len(call_args) != len(functions[name]['params']):
                raise ValueError(f"número incorrecto de parámetros en {name} (esperado {len(functions[name]['params'])}, recibido {len(call_args)})")
            param_map = dict(zip(functions[name]['params'], call_args))
            result = evaluate(functions[name]['expr'], param_map)
            expr = expr.replace(match.group(0), str(result))
    
    try:
        result = eval(expr)
        return int(result) if result == int(result) else result
    except ZeroDivisionError:
        raise ZeroDivisionError("división por cero")

def process_file(filename):
    with open(filename, 'r') as f:
        tokens = tokenize(f.read())
    
    i = 0
    while i < len(tokens):
        if tokens[i] == 'func':
            i = parse_function(tokens, i)
        elif tokens[i] == 'print':
            try:
                # Find function call after print
                j = i + 1
                paren_count = 0
                while j < len(tokens):
                    if tokens[j] == '(': paren_count += 1
                    elif tokens[j] == ')': paren_count -= 1
                    elif tokens[j] == ';' and paren_count == 0: break
                    j += 1
                result = evaluate(tokens[i+1:j])
                print(result)
                i = j + 1
            except Exception as e:
                print(f"Error: {e}")
                i += 1
        else:
            i += 1

# Execute
process_file("codigo.txt")