#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H

#include <stdexcept>
#include <utility>

namespace queen_attack {

class Queen {
public:
    explicit Queen(int row, int column);
    int row() const;
    int column() const;

private:
    int row_;
    int column_;
};

class chess_board {
public:
    chess_board(std::pair<int, int> white, std::pair<int, int> black);
    std::pair<int, int> white() const;
    std::pair<int, int> black() const;
    bool can_attack() const;

private:
    std::pair<int, int> white_;
    std::pair<int, int> black_;
};

bool can_attack(const Queen& a, const Queen& b);

}  // namespace queen_attack

#endif // QUEEN_ATTACK_H
