import java.util.Random;

public class MazeGenerator {

    public char[][] generatePerfectMaze(int rows, int columns) {
        return generatePerfectMaze(rows, columns, new Random().nextInt());
    }

    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        if (rows < 5 || rows > 100 || columns < 5 || columns > 100) {
            throw new IllegalArgumentException("Maze dimensions must be between 5 and 100");
        }

        Random random = new Random(seed);
        int height = 2 * rows + 1;
        int width = 2 * columns + 1;
        int[][] maze = new int[height][width];

        // Initialize all positions as walls (1 = wall, 0 = passage)
        for (int i = 0; i < height; i++) {
            for (int j = 0; j < width; j++) {
                maze[i][j] = 1;
            }
        }

        // Use randomized DFS (recursive backtracker) to carve passages
        boolean[][] visited = new boolean[rows][columns];
        int[][] stack = new int[rows * columns][2];
        int top = 0;
        stack[top][0] = 0;
        stack[top][1] = 0;
        visited[0][0] = true;
        maze[1][1] = 0;

        int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

        while (top >= 0) {
            int r = stack[top][0];
            int c = stack[top][1];
            int[] neighbors = new int[4];
            int count = 0;
            for (int d = 0; d < 4; d++) {
                int nr = r + dirs[d][0];
                int nc = c + dirs[d][1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < columns && !visited[nr][nc]) {
                    neighbors[count++] = d;
                }
            }
            if (count == 0) {
                top--;
            } else {
                int idx = random.nextInt(count);
                int d = neighbors[idx];
                int nr = r + dirs[d][0];
                int nc = c + dirs[d][1];
                // Remove wall between current cell and chosen neighbor
                maze[1 + 2 * r + dirs[d][0]][1 + 2 * c + dirs[d][1]] = 0;
                // Mark neighbor cell as passage
                maze[1 + 2 * nr][1 + 2 * nc] = 0;
                visited[nr][nc] = true;
                top++;
                stack[top][0] = nr;
                stack[top][1] = nc;
            }
        }

        // Place entrance (⇨) on left edge: find the first passage row on the left edge
        for (int i = 1; i < height; i += 2) {
            if (maze[i][0] == 0) {
                maze[i][0] = 0;
                break;
            }
        }
        // If no passage found on left edge, open the first passage row
        boolean entrancePlaced = false;
        for (int i = 1; i < height; i += 2) {
            if (maze[i][0] == 0) {
                entrancePlaced = true;
                break;
            }
        }
        if (!entrancePlaced) {
            // Open the first passage row on the left edge
            for (int i = 1; i < height; i += 2) {
                if (maze[i][1] == 0) {
                    maze[i][0] = 0;
                    break;
                }
            }
        }

        // Place exit (⇨) on right edge: find the last passage row on the right edge
        boolean exitPlaced = false;
        for (int i = height - 2; i >= 1; i -= 2) {
            if (maze[i][width - 1] == 0) {
                exitPlaced = true;
                break;
            }
        }
        if (!exitPlaced) {
            // Open the last passage row on the right edge
            for (int i = height - 2; i >= 1; i -= 2) {
                if (maze[i][width - 2] == 0) {
                    maze[i][width - 1] = 0;
                    break;
                }
            }
        }

        // Convert to box-drawing characters
        char[][] result = new char[height][width];
        for (int i = 0; i < height; i++) {
            for (int j = 0; j < width; j++) {
                if (maze[i][j] == 0) {
                    result[i][j] = ' ';
                } else {
                    // Determine box-drawing character based on adjacent passages
                    boolean up = (i > 0 && maze[i - 1][j] == 0);
                    boolean down = (i < height - 1 && maze[i + 1][j] == 0);
                    boolean left = (j > 0 && maze[i][j - 1] == 0);
                    boolean right = (j < width - 1 && maze[i][j + 1] == 0);

                    if (up && down && left && right) {
                        result[i][j] = '┼';
                    } else if (up && down && left) {
                        result[i][j] = '┤';
                    } else if (up && down && right) {
                        result[i][j] = '├';
                    } else if (left && right && up) {
                        result[i][j] = '┴';
                    } else if (left && right && down) {
                        result[i][j] = '┬';
                    } else if (up && down) {
                        result[i][j] = '│';
                    } else if (left && right) {
                        result[i][j] = '─';
                    } else if (up && left) {
                        result[i][j] = '┘';
                    } else if (up && right) {
                        result[i][j] = '┐';
                    } else if (down && left) {
                        result[i][j] = '└';
                    } else if (down && right) {
                        result[i][j] = '┌';
                    } else if (up || down) {
                        result[i][j] = '│';
                    } else if (left || right) {
                        result[i][j] = '─';
                    } else {
                        result[i][j] = '─';
                    }
                }
            }
        }

        // Place entrance (⇨) on left edge
        for (int i = 1; i < height; i += 2) {
            if (maze[i][0] == 0) {
                result[i][0] = '⇨';
                break;
            }
        }
        // Place exit (⇨) on right edge
        for (int i = height - 2; i >= 1; i -= 2) {
            if (maze[i][width - 1] == 0) {
                result[i][width - 1] = '⇨';
                break;
            }
        }

        return result;
    }
}
