class BottleSong {

    String recite(int startBottles, int takeDown) {
        StringBuilder sb = new StringBuilder();
        String[] numbers = {"no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"};

        for (int i = 0; i < takeDown; i++) {
            int current = startBottles - i;
            int next = current - 1;

            String currentCap = capitalize(numbers[current]);
            String currentBottle = current == 1 ? "bottle" : "bottles";
            String nextWord = numbers[next];
            String nextBottle = next == 1 ? "bottle" : "bottles";

            sb.append(currentCap).append(" green ").append(currentBottle).append(" hanging on the wall,\n");
            sb.append(currentCap).append(" green ").append(currentBottle).append(" hanging on the wall,\n");
            sb.append("And if one green bottle should accidentally fall,\n");
            sb.append("There'll be ").append(nextWord).append(" green ").append(nextBottle).append(" hanging on the wall.\n");

            if (i < takeDown - 1) {
                sb.append("\n");
            }
        }

        return sb.toString();
    }

    private String capitalize(String s) {
        return s.substring(0, 1).toUpperCase() + s.substring(1);
    }

}
