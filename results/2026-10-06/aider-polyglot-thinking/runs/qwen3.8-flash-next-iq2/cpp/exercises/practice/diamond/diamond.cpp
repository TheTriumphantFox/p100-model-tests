#include "diamond.h"

#include <string>
#include <vector>

namespace diamond {

std::vector<std::string> rows(char letter) {
    int n = letter - 'A';
    int size = 2 * n + 1;
    std::vector<std::string> result;

    for (int i = 0; i <= n; i++) {
        std::string row(size, ' ');
        char c = 'A' + i;
        row[n - i] = c;
        row[n + i] = c;
        result.push_back(row);
    }
    for (int i = n - 1; i >= 0; i--) {
        std::string row(size, ' ');
        char c = 'A' + i;
        row[n - i] = c;
        row[n + i] = c;
        result.push_back(row);
    }

    return result;
}

}  // namespace diamond
