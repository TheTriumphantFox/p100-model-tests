pub fn answer(command: &str) -> Option<i32> {
    let inner = command.strip_prefix("What is ")?;
    let inner = inner.strip_suffix("?")?;

    let tokens: Vec<&str> = inner.split_whitespace().collect();
    if tokens.is_empty() {
        return None;
    }

    let mut pos = 0;
    let mut result = parse_number(&tokens, &mut pos)?;

    while pos < tokens.len() {
        let (op, consumed) = parse_operator(&tokens, pos)?;
        pos += consumed;

        if pos >= tokens.len() {
            return None;
        }

        let operand = parse_number(&tokens, &mut pos)?;
        result = apply_op(op, result, operand)?;
    }

    Some(result)
}

fn parse_number(tokens: &[&str], pos: &mut usize) -> Option<i32> {
    let token = *tokens.get(*pos)?;
    let num = token.parse::<i32>().ok()?;
    *pos += 1;
    Some(num)
}

fn parse_operator(tokens: &[&str], pos: usize) -> Option<(char, usize)> {
    match tokens[pos] {
        "plus" => Some(('+', 1)),
        "minus" => Some(('-', 1)),
        "multiplied" if tokens.get(pos + 1) == Some(&"by") => Some(('*', 2)),
        "divided" if tokens.get(pos + 1) == Some(&"by") => Some(('/', 2)),
        _ => None,
    }
}

fn apply_op(op: char, a: i32, b: i32) -> Option<i32> {
    match op {
        '+' => Some(a + b),
        '-' => Some(a - b),
        '*' => Some(a * b),
        '/' => {
            if b == 0 {
                None
            } else {
                Some(a / b)
            }
        }
        _ => None,
    }
}
