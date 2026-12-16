package cryptosquare

import (
	"math"
	"strings"
	"unicode"
)

func Encode(pt string) string {
	// Normalize: keep only alphanumeric, downcase
	var normalized strings.Builder
	for _, ch := range pt {
		if unicode.IsLetter(ch) || unicode.IsDigit(ch) {
			normalized.WriteRune(unicode.ToLower(ch))
		}
	}
	s := normalized.String()
	n := len(s)
	if n == 0 {
		return ""
	}

	// Find c and r: smallest c such that r*c >= n, c >= r, c-r <= 1
	c := int(math.Ceil(math.Sqrt(float64(n))))
	r := int(math.Ceil(float64(n) / float64(c)))

	// Read down columns, each column forms a chunk of length r
	chunks := make([]string, c)
	for col := 0; col < c; col++ {
		var chunk strings.Builder
		for row := 0; row < r; row++ {
			idx := row*c + col
			if idx < n {
				chunk.WriteByte(s[idx])
			} else {
				chunk.WriteByte(' ')
			}
		}
		chunks[col] = chunk.String()
	}

	return strings.Join(chunks, " ")
}
