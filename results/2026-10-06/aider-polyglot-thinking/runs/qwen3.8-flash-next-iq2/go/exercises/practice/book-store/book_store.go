package bookstore

import "sort"

func Cost(books []int) int {
	counts := make([]int, 5)
	for _, book := range books {
		counts[book-1]++
	}

	// Sort counts descending
	sort.Sort(sort.Reverse(sort.IntSlice(counts)))

	// Remove trailing zeros
	n := 5
	for n > 0 && counts[n-1] == 0 {
		n--
	}

	// Greedily form groups from largest to smallest
	groups := make([]int, 0)
	remaining := make([]int, n)
	copy(remaining, counts[:n])

	for size := n; size >= 1; size-- {
		min := remaining[0]
		for i := 1; i < size; i++ {
			if remaining[i] < min {
				min = remaining[i]
			}
		}
		if min > 0 {
			for i := 0; i < size; i++ {
				remaining[i] -= min
			}
			for i := 0; i < min; i++ {
				groups = append(groups, size)
			}
		}
	}

	// Count groups of each size
	groupCounts := make([]int, 6)
	for _, g := range groups {
		groupCounts[g]++
	}

	// Optimization: for each pair of (5,3), check if (4,4) is cheaper
	// 5+3: 5*600 + 3*720 = 5160
	// 4+4: 4*640 + 4*640 = 5120 (cheaper!)
	pairs := groupCounts[5]
	if groupCounts[3] < pairs {
		pairs = groupCounts[3]
	}
	groupCounts[5] -= pairs
	groupCounts[3] -= pairs
	groupCounts[4] += 2 * pairs

	// Calculate total cost (discounts per book: 800, 760, 720, 640, 600)
	discounts := [6]int{0, 800, 760, 720, 640, 600}
	total := 0
	for i := 1; i <= 5; i++ {
		total += groupCounts[i] * i * discounts[i]
	}

	return total
}
