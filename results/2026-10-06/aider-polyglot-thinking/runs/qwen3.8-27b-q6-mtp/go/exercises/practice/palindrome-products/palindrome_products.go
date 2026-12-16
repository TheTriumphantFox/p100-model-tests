package palindrome

import (
	"errors"
	"strconv"
)

// Product holds a palindrome product and its factor pairs.
type Product struct {
	Product       int
	Factorizations [][2]int
}

func isPalindrome(n int) bool {
	s := strconv.Itoa(n)
	for i, j := 0, len(s)-1; i < j; i, j = i+1, j-1 {
		if s[i] != s[j] {
			return false
		}
	}
	return true
}

func Products(fmin, fmax int) (Product, Product, error) {
	var smallest, largest Product
	smallestFound := false
	largestFound := false

	for i := fmin; i <= fmax; i++ {
		for j := i; j <= fmax; j++ {
			product := i * j
			if !isPalindrome(product) {
				continue
			}

			if !smallestFound || product < smallest.Product {
				smallest = Product{Product: product, Factorizations: [][2]int{{i, j}}}
				smallestFound = true
			} else if product == smallest.Product {
				smallest.Factorizations = append(smallest.Factorizations, [2]int{i, j})
			}

			if !largestFound || product > largest.Product {
				largest = Product{Product: product, Factorizations: [][2]int{{i, j}}}
				largestFound = true
			} else if product == largest.Product {
				largest.Factorizations = append(largest.Factorizations, [2]int{i, j})
			}
		}
	}

	if !smallestFound {
		return Product{}, Product{}, errors.New("no palindromes found")
	}

	return smallest, largest, nil
}
