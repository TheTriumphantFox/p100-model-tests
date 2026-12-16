//
// This is only a SKELETON file for the 'Palindrome Products' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class Palindromes {
  static generate({ minFactor, maxFactor }) {
    if (minFactor > maxFactor) {
      throw new Error('min must be <= max');
    }

    let smallest = null;
    let smallestFactors = [];
    let largest = null;
    let largestFactors = [];

    const isPalindrome = (num) => {
      const str = String(num);
      return str === str.split('').reverse().join('');
    };

    for (let a = minFactor; a <= maxFactor; a++) {
      for (let b = a; b <= maxFactor; b++) {
        const product = a * b;

        if (isPalindrome(product)) {
          // Update smallest
          if (smallest === null || product < smallest) {
            smallest = product;
            smallestFactors = [[a, b]];
          } else if (product === smallest) {
            smallestFactors.push([a, b]);
          }

          // Update largest
          if (largest === null || product > largest) {
            largest = product;
            largestFactors = [[a, b]];
          } else if (product === largest) {
            largestFactors.push([a, b]);
          }
        }
      }
    }

    const smallestResult = smallest === null
      ? { value: null, factors: [] }
      : { value: smallest, factors: smallestFactors };

    const largestResult = largest === null
      ? { value: null, factors: [] }
      : { value: largest, factors: largestFactors };

    return { smallest: smallestResult, largest: largestResult };
  }
}
