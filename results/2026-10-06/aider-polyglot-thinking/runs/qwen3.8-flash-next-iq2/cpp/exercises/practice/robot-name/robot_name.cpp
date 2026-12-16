#include "robot_name.h"
#include <string>
#include <set>
#include <cstdlib>
#include <ctime>

namespace robot_name {

std::set<std::string> robot::used_names_;

std::string robot::generate_name() {
    static bool seeded = false;
    if (!seeded) {
        std::srand(static_cast<unsigned>(std::time(nullptr)));
        seeded = true;
    }

    std::string name;
    do {
        name.clear();
        name += static_cast<char>('A' + std::rand() % 26);
        name += static_cast<char>('A' + std::rand() % 26);
        name += std::to_string(std::rand() % 10);
        name += std::to_string(std::rand() % 10);
        name += std::to_string(std::rand() % 10);
    } while (used_names_.count(name));

    used_names_.insert(name);
    return name;
}

std::string robot::name() const {
    if (name_.empty()) {
        name_ = generate_name();
    }
    return name_;
}

void robot::reset() {
    name_.clear();
}

}  // namespace robot_name
