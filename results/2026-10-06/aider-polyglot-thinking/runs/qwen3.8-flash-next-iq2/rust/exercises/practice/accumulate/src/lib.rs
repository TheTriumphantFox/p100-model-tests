/// What should the type of _function be?
pub fn map(input: Vec<i32>, _function: fn(i32) -> i32) -> Vec<i32> {
    let mut result: Vec<i32> = Vec::new();
    for item in input {
        result.push(_function(item));
    }
    result
}
