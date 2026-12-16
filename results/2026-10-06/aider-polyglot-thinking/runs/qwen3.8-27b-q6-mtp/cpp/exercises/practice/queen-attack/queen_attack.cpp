#include "queen_attack.h"

#include <cstdlib>

namespace queen_attack {

Queen::Queen(int row, int column) : row_(row), column_(column) {
    if (row < 0 || row > 7 || column < 0 || column > 7) {
        throw std::domain_error("Invalid position on the board");
    }
}

int Queen::row() const { return row_; }
int Queen::column() const { return column_; }

bool can_attack(const Queen& a, const Queen& b) {
    if (a.row() == b.row() && a.column() == b.column()) {
        throw std::domain_error("Queens cannot share the same position");
    }
    if (a.row() == b.row()) return true;
    if (a.column() == b.column()) return true;
    if (std::abs(a.row() - b.row()) == std::abs(a.column() - b.column())) return true;
    return false;
}

chess_board::chess_board(std::pair<int, int> white, std::pair<int, int> black)
    : white_(white), black_(black) {
    if (white_.first < 0 || white_.first > 7 || white_.second < 0 || white_.second > 7 ||
        black_.first < 0 || black_.first > 7 || black_.second < 0 || black_.second > 7) {
        throw std::domain_error("Invalid position on the board");
    }
    if (white_ == black_) {
        throw std::domain_error("Queens cannot share the same position");
    }
}

std::pair<int, int> chess_board::white() const { return white_; }
std::pair<int, int> chess_board::black() const { return black_; }

bool chess_board::can_attack() const {
    if (white_.first == black_.first) return true;
    if (white_.second == black_.second) return true;
    if (std::abs(white_.first - black_.first) == std::abs(white_.second - black_.second)) return true;
    return false;
}

}  // namespace queen_attack
