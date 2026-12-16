#include "robot_name.h"

#include <random>

namespace robot_name {

std::set<std::string> robot::_used_names;

static std::mt19937 engine(std::random_device{}());

std::string robot::name() const {
    if (_name.empty()) {
        std::uniform_int_distribution<int> letter(0, 25);
        std::uniform_int_distribution<int> digit(0, 9);

        do {
            std::string new_name;
            new_name += 'A' + letter(engine);
            new_name += 'A' + letter(engine);
            new_name += '0' + digit(engine);
            new_name += '0' + digit(engine);
            new_name += '0' + digit(engine);
            if (_used_names.insert(new_name).second) {
                _name = new_name;
            }
        } while (_name.empty());
    }
    return _name;
}

void robot::reset() {
    _name.clear();
}

}  // namespace robot_name
