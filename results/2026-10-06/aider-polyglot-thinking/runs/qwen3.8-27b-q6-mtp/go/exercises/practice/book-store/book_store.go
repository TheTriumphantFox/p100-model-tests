package bookstore

import "sort"

func Cost(books []int) int {
	counts := [5]int{}
	for _, b := range books {
		counts[b-1]++
	}

	c := [5]int{counts[0], counts[1], counts[2], counts[3], counts[4]}
	sort.Slice(c[:], func(i, j int) bool { return c[i] > c[j] })

	g5 := c[4]
	for i := 0; i < 5; i++ {
		c[i] -= g5
	}

	g4 := c[3]
	for i := 0; i < 4; i++ {
		c[i] -= g4
	}

	g3 := c[2]
	for i := 0; i < 3; i++ {
		c[i] -= g3
	}

	g2 := c[1]
	for i := 0; i < 2; i++ {
		c[i] -= g2
	}

	g1 := c[0]

	// Optimization: each pair of (group of 5 + group of 3) → two groups of 4 saves 40 cents
	convert := g5
	if g3 < convert {
		convert = g3
	}
	g5 -= convert
	g3 -= convert
	g4 += 2 * convert

	return g1*800 + g2*1520 + g3*2160 + g4*2560 + g5*3000
}
