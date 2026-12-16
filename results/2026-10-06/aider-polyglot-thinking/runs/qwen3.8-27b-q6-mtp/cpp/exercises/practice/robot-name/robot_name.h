#if !defined(ROBOT_NAME_H)
#define ROBOT_NAME_H

#include <string>
#include <set>

namespace robot_name {

class robot {
public:
    std::string name() const;
    void reset();

private:
    mutable std::string _name;
    static std::set<std::string> _used_names;
};

}  // namespace robot_name

#endif // ROBOT_NAME_H
