import java.util.ArrayList;
import java.util.List;

class BowlingGame {

    private List<Integer> rolls = new ArrayList<>();
    private boolean gameOver = false;

    void roll(int pins) {
        if (gameOver) {
            throw new IllegalStateException("Game is over");
        }
        if (pins < 0 || pins > 10) {
            throw new IllegalStateException("Pins must be between 0 and 10");
        }
        if (!rolls.isEmpty() && rolls.get(rolls.size() - 1) != 10 && rolls.get(rolls.size() - 1) + pins > 10) {
            throw new IllegalStateException("Frame total cannot exceed 10");
        }
        rolls.add(pins);
        updateGameState();
    }

    private void updateGameState() {
        int rollIndex = 0;
        int frame = 0;
        while (frame < 10 && rollIndex < rolls.size()) {
            if (rolls.get(rollIndex) == 10) {
                rollIndex += 1;
                frame += 1;
            } else if (rollIndex + 1 < rolls.size() && rolls.get(rollIndex) + rolls.get(rollIndex + 1) == 10) {
                rollIndex += 2;
                frame += 1;
            } else if (rollIndex + 1 < rolls.size()) {
                rollIndex += 2;
                frame += 1;
            } else {
                break;
            }
        }

        if (frame >= 10) {
            int ri = 0;
            int f = 0;
            while (f < 9 && ri < rolls.size()) {
                if (rolls.get(ri) == 10) {
                    ri += 1;
                    f += 1;
                } else if (ri + 1 < rolls.size() && rolls.get(ri) + rolls.get(ri + 1) == 10) {
                    ri += 2;
                    f += 1;
                } else if (ri + 1 < rolls.size()) {
                    ri += 2;
                    f += 1;
                } else {
                    break;
                }
            }
            if (ri < rolls.size() && rolls.get(ri) == 10) {
                if (rolls.size() >= ri + 3) {
                    gameOver = true;
                }
            } else if (ri + 1 < rolls.size() && rolls.get(ri) + rolls.get(ri + 1) == 10) {
                if (rolls.size() >= ri + 3) {
                    gameOver = true;
                }
            } else if (ri + 1 < rolls.size()) {
                if (rolls.size() >= ri + 2) {
                    gameOver = true;
                }
            }
        }
    }

    int score() {
        if (!gameOver) {
            throw new IllegalStateException("Game is not complete");
        }
        int score = 0;
        int rollIndex = 0;

        for (int frame = 0; frame < 10; frame++) {
            if (isStrike(rollIndex)) {
                score += 10 + getRoll(rollIndex + 1) + getRoll(rollIndex + 2);
                rollIndex += 1;
            } else if (isSpare(rollIndex)) {
                score += 10 + getRoll(rollIndex + 2);
                rollIndex += 2;
            } else {
                score += getRoll(rollIndex) + getRoll(rollIndex + 1);
                rollIndex += 2;
            }
        }

        return score;
    }

    private boolean isStrike(int rollIndex) {
        return getRoll(rollIndex) == 10;
    }

    private boolean isSpare(int rollIndex) {
        return getRoll(rollIndex) + getRoll(rollIndex + 1) == 10;
    }

    private int getRoll(int index) {
        if (index < rolls.size()) {
            return rolls.get(index);
        }
        return 0;
    }
}
