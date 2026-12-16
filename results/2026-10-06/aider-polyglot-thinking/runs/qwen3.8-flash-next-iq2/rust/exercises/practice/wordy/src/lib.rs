pub fn answer(command: &str) -> Option<i32> {
    if !command.starts_with("What is ") || !command.ends_with('?') {
        return None;
    }

    let expression = &command[8..command.len() - 1];
    let tokens: Vec<&str> = expression.split_whitespace().collect();

    if tokens.is_empty() {
        return None;
    }

    // Validate tokens: numbers and operators must alternate, with "by" allowed after "multiplied" or "divided"
    let mut expect_number = true;
    let mut prev_op: Option<&str> = None;

    for token in &tokens {
        if expect_number {
            if token.parse::<i32>().is_err() {
                return None;
            }
            expect_number = false;
        } else {
            match *token {
                "plus" | "minus" | "multiplied" | "divided" => {
                    prev_op = Some(*token);
                    expect_number = true;
                }
                "by" => {
                    // "by" is only valid as part of "multiplied by" or "divided by"
                    match prev_op {
                        Some("multiplied") | Some("divided") => {
                            // still expecting a number after "by"
                            expect_number = true;
                        }
                        _ => return None,
                    }
                }
                _ => return None,
            }
        }
    }

    // Must end with a number
    if !expect_number {
        return None;
    }

    // Evaluate left to right
    let mut iter = tokens.iter();
    let first_token = iter.next().unwrap();
    let mut result: i32 = first_token.parse().unwrap();

    while let Some(token) = iter.next() {
        // Skip "by" tokens
        if *token == "by" {
            continue;
        }

        let op = *token;
        let num_str = match iter.next() {
            Some(s) => *s,
            None => return None,
        };
        let num: i32 = num_str.parse().unwrap();

        match op {
            "plus" => result += num,
            "minus" => result -= num,
            "multiplied" => result *= num,
            "divided" => result /= num,
            _ => return None,
        }
    }

    Some(result)
}
