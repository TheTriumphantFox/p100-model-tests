class BottleSong {

    String recite(int startBottles, int takeDown) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < takeDown; i++) {
            int currentBottles = startBottles - i;
            int remainingBottles = currentBottles - 1;
            
            String currentWord = currentBottles == 1 ? "One" : numberToWord(currentBottles);
            String remainingWord = remainingBottles == 1 ? "one" : numberToWord(remainingBottles).toLowerCase();
            String bottleWord = currentBottles == 1 ? "bottle" : "bottles";
            String remainingBottleWord = remainingBottles == 1 ? "bottle" : "bottles";
            
            if (remainingBottles == 0) {
                sb.append(String.format("%s green %s hanging on the wall,\n", currentWord, bottleWord));
                sb.append(String.format("%s green %s hanging on the wall,\n", currentWord, bottleWord));
                sb.append("And if one green bottle should accidentally fall,\n");
                sb.append("There'll be no green bottles hanging on the wall.\n");
            } else {
                sb.append(String.format("%s green %s hanging on the wall,\n", currentWord, bottleWord));
                sb.append(String.format("%s green %s hanging on the wall,\n", currentWord, bottleWord));
                sb.append("And if one green bottle should accidentally fall,\n");
                sb.append(String.format("There'll be %s green %s hanging on the wall.\n", remainingWord, remainingBottleWord));
            }
            
            if (i < takeDown - 1) {
                sb.append("\n");
            }
        }
        return sb.toString();
    }

    private String numberToWord(int n) {
        switch (n) {
            case 1: return "One";
            case 2: return "Two";
            case 3: return "Three";
            case 4: return "Four";
            case 5: return "Five";
            case 6: return "Six";
            case 7: return "Seven";
            case 8: return "Eight";
            case 9: return "Nine";
            case 10: return "Ten";
            default: return String.valueOf(n);
        }
    }

}
