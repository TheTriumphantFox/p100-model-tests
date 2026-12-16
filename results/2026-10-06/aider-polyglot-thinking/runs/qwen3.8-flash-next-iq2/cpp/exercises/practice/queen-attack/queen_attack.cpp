#include "queen_attack.h"
#include <cstdlib>

namespace queen_attack {

chess_board::chess_board(position white, position black)
    : white_(white), black_(black) {
    if (white_.first < 0 || white_.first > 7 || white_.second < 0 || white_.second > 7) {
        throw std::domain_error("Invalid white queen position");
    }
    if (black_.first < 0 || black_.first > 7 || black_.second < 0 || black_.second > 7) {
        throw std::domain_error("Invalid black queen position");
    }
    if (white_.first == black_.first && white_.second == black_.second) {
        throw std::domain_error("Queens cannot occupy the same position");
    }
}

bool chess_board::can_attack() const {
    // Same row
    if (white_.first == black_.first) {
        return true;
    }
    // Same column
    if (white_.second == black_.second) {
        return true;
    }
    // Same diagonal: absolute difference of rows equals absolute difference of columns
    int row_diff = std::abs(white_.first - black_.first);
    int col_diff = std::abs(white_.second - black_.second);
    if (row_diff == col_diff) {
        return true;
    }
    return false;
}

position chess_board::white() const {
    return white_;
}

position chess_board::black() const {
    return black_;
}

}  // namespace queen_attack
