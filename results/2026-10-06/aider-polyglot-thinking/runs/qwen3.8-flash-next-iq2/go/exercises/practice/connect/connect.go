package connect

import (
	"strings"
)

func ResultOf(lines []string) (string, error) {
	// Parse the board
	board := make([][]byte, 0, len(lines))
	maxCols := 0
	for _, line := range lines {
		trimmed := strings.TrimSpace(line)
		if trimmed == "" {
			continue
		}
		parts := strings.Fields(trimmed)
		row := make([]byte, 0, len(parts))
		for _, p := range parts {
			if len(p) > 0 {
				row = append(row, p[0])
			}
		}
		if len(row) > maxCols {
			maxCols = len(row)
		}
		board = append(board, row)
	}

	if len(board) == 0 {
		return "", nil
	}

	rows := len(board)
	cols := maxCols

	// Check for O (Top to Bottom)
	visitedO := make([][]bool, rows)
	for i := range visitedO {
		visitedO[i] = make([]bool, cols)
	}
	for c := 0; c < cols; c++ {
		if c < len(board[0]) && board[0][c] == 'O' {
			if checkWin(board, visitedO, 0, c, rows, cols, 'O') {
				return "O", nil
			}
		}
	}

	// Check for X (Left to Right)
	visitedX := make([][]bool, rows)
	for i := range visitedX {
		visitedX[i] = make([]bool, cols)
	}
	for r := 0; r < rows; r++ {
		if r < len(board) && len(board[r]) > 0 && board[r][0] == 'X' {
			if checkWin(board, visitedX, r, 0, rows, cols, 'X') {
				return "X", nil
			}
		}
	}

	return "", nil
}

func checkWin(board [][]byte, visited [][]bool, startR, startC, rows, cols int, player byte) bool {
	// BFS
	queue := [][2]int{{startR, startC}}
	visited[startR][startC] = true

	for len(queue) > 0 {
		curr := queue[0]
		queue = queue[1:]
		r, c := curr[0], curr[1]

		// Check if we reached the target side
		if player == 'O' && r == rows-1 {
			return true
		}
		if player == 'X' && c == cols-1 {
			return true
		}

		// Neighbors in hex grid (offset coordinates)
		neighbors := [][2]int{
			{r - 1, c}, {r - 1, c + 1},
			{r, c - 1}, {r, c + 1},
			{r + 1, c - 1}, {r + 1, c},
		}

		for _, n := range neighbors {
			nr, nc := n[0], n[1]
			if nr >= 0 && nr < rows && nc >= 0 && nc < cols && nc < len(board[nr]) {
				if !visited[nr][nc] && board[nr][nc] == player {
					visited[nr][nc] = true
					queue = append(queue, [2]int{nr, nc})
				}
			}
		}
	}
	return false
}
