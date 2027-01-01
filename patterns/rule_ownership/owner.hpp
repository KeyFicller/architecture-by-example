#pragma once
#include <functional>

namespace rules {
// ############ owner.hpp
using Submit = std::function<bool(int)>;
// @to_implement Supply the private write operation at assembly time.
inline Submit owner(int limit, std::function<void(int)> write) {
    return [=](int amount) {
        if (amount > limit) return false;
        write(amount);
        return true;
    };
}

// ############ entry.hpp
inline bool handle(int amount, const Submit& submit) {
    return submit(amount);
}

// ############ assembly.hpp
inline Submit assemble(int limit, std::function<void(int)> write) {
    auto submit = owner(limit, write);
    return [submit](int amount) { return handle(amount, submit); };
}
}
