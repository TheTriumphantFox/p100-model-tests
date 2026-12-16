from fizz import fizz_buzz

# Test fizzbuzz(15)
expected = ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"]
result = fizz_buzz(15)

assert result == expected, f"Expected {expected}, got {result}"
print("OK")
