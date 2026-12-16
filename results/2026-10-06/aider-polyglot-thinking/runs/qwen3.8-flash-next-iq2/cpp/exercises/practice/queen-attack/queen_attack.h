#if !defined(QUEEN_ATTACK_H)
#define QUEEN_ATTACK_H

#include <stdexcept>
#include <utility>

namespace queen_attack {

using position = std::pair<int, int>;

class chess_board {
public:
    chess_board(position white, position black);
    bool can_attack() const;
    position white() const;
    position black() const;

private:
    position white_;
    position black_;
};

}  // namespace queen_attack

#endif // QUEEN_ATTACK_H
