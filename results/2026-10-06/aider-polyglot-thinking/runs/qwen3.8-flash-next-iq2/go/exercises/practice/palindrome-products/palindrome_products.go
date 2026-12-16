package palindrome

import "fmt"

type Product struct {
	Value          int
	Factorizations [][2]int
}

func isPalindrome(n int) bool {
	if n < 0 {
		return false
	}
	s := fmt.Sprintf("%d", n)
	for i, j := 0, len(s)-1; i < j; i, j = i+1, j-1 {
		if s[i] != s[j] {
			return false
		}
	}
	return true
}

func Products(fmin, fmax int) (Product, Product, error) {
	if fmin > fmax {
		return Product{}, Product{}, fmt.Errorf("given fmin=%d is greater than fmax=%d", fmin, fmax)
	}

	minP := Product{Value: -1}
	maxP := Product{Value: -1}

	for i := fmin; i <= fmax; i++ {
		for j := i; j <= fmax; j++ {
			p := i * j
			if isPalindrome(p) {
				if minP.Value == -1 || p < minP.Value {
					minP = Product{Value: p, Factorizations: [][2]int{{i, j}}}
				} else if p == minP.Value {
					minP.Factorizations = append(minP.Factorizations, [2]int{i, j})
				}
				if maxP.Value == -1 || p > maxP.Value {
					maxP = Product{Value: p, Factorizations: [][2]int{{i, j}}}
				} else if p == maxP.Value {
					maxP.Factorizations = append(maxP.Factorizations, [2]int{i, j})
				}
			}
		}
	}

	if minP.Value == -1 {
		return Product{}, Product{}, fmt.Errorf("no palindromic products found in range [%d, %d]", fmin, fmax)
	}

	return minP, maxP, nil
}
