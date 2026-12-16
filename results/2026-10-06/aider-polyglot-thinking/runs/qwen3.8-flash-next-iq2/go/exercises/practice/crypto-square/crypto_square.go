package cryptosquare

import (
	"math"
	"strings"
	"unicode"
)

func Encode(pt string) string {
	// Normalize: remove spaces and punctuation, downcase
	var normalized strings.Builder
	for _, r := range pt {
		if unicode.IsLetter(r) || unicode.IsDigit(r) {
			normalized.WriteRune(unicode.ToLower(r))
		}
	}
	msg := normalized.String()

	if len(msg) == 0 {
		return ""
	}

	// Determine rectangle dimensions
	length := len(msg)
	r := int(math.Floor(math.Sqrt(float64(length))))
	c := int(math.Ceil(math.Sqrt(float64(length))))
	if r*c < length {
		r++
	}

	// Read down columns to produce encoded chunks
	chunks := make([]string, c)
	for j := 0; j < c; j++ {
		var chunk strings.Builder
		for i := 0; i < r; i++ {
			idx := i*c + j
			if idx < length {
				chunk.WriteByte(msg[idx])
			} else {
				chunk.WriteByte(' ')
			}
		}
		chunks[j] = chunk.String()
	}

	return strings.Join(chunks, " ")
}
