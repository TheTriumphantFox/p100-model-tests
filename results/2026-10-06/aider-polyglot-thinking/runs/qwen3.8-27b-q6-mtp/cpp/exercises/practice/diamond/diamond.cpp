#include "diamond.h"

#include <cctype>
#include <string>
#include <vector>

namespace diamond {

std::vector<std::string> rows(char letter) {
    int n = std::toupper(letter) - 'A';
    int size = 2 * n + 1;
    std::vector<std::string> result;

    for (int i = 0; i < size; ++i) {
        int level = (i <= n) ? i : (2 * n - i);
        char ch = static_cast<char>('A' + level);
        int leading = n - level;

        std::string row(size, ' ');
        if (level == 0) {
            row[n] = 'A';
        } else {
            row[leading] = ch;
            row[size - 1 - leading] = ch;
        }
        result.push_back(row);
    }

    return result;
}

}  // namespace diamond
