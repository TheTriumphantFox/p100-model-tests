import java.util.ArrayList;
import java.util.List;

class BowlingGame {

    private final List<Integer> rolls = new ArrayList<>();
    private int currentFrame = 0;
    private int rollInFrame = 0;
    private int firstRollInFrame = -1;
    private boolean gameOver = false;

    void roll(int pins) {
        if (gameOver) {
            throw new IllegalStateException("Game is over");
        }
        if (pins < 0 || pins > 10) {
            throw new IllegalStateException("Pins must be between 0 and 10");
        }

        if (currentFrame < 9) {
            if (rollInFrame == 1 && firstRollInFrame + pins > 10) {
                throw new IllegalStateException("Two rolls in a frame can not score more than 10 points");
            }
        } else {
            if (rollInFrame == 1) {
                if (firstRollInFrame < 10 && firstRollInFrame + pins > 10) {
                    throw new IllegalStateException("Two rolls in a frame can not score more than 10 points");
                }
            } else if (rollInFrame == 2) {
                int secondRoll = rolls.get(rolls.size() - 1);
                if (secondRoll < 10 && secondRoll + pins > 10) {
                    throw new IllegalStateException("Two rolls in a frame can not score more than 10 points");
                }
            }
        }

        rolls.add(pins);

        if (currentFrame < 9) {
            if (rollInFrame == 0) {
                firstRollInFrame = pins;
                if (pins == 10) {
                    currentFrame++;
                    rollInFrame = 0;
                    firstRollInFrame = -1;
                } else {
                    rollInFrame = 1;
                }
            } else {
                currentFrame++;
                rollInFrame = 0;
                firstRollInFrame = -1;
            }
        } else {
            if (rollInFrame == 0) {
                firstRollInFrame = pins;
                rollInFrame = 1;
            } else if (rollInFrame == 1) {
                if (firstRollInFrame == 10) {
                    rollInFrame = 2;
                } else if (firstRollInFrame + pins == 10) {
                    rollInFrame = 2;
                } else {
                    gameOver = true;
                }
            } else {
                gameOver = true;
            }
        }
    }

    int score() {
        if (!gameOver) {
            throw new IllegalStateException("Game is not complete");
        }

        int totalScore = 0;
        int index = 0;

        for (int frame = 0; frame < 10; frame++) {
            if (frame < 9) {
                if (rolls.get(index) == 10) {
                    totalScore += 10 + rolls.get(index + 1) + rolls.get(index + 2);
                    index += 1;
                } else if (rolls.get(index) + rolls.get(index + 1) == 10) {
                    totalScore += 10 + rolls.get(index + 2);
                    index += 2;
                } else {
                    totalScore += rolls.get(index) + rolls.get(index + 1);
                    index += 2;
                }
            } else {
                while (index < rolls.size()) {
                    totalScore += rolls.get(index);
                    index++;
                }
            }
        }

        return totalScore;
    }

}
