#pragma once

namespace rules {
// ############ owner.hpp
template<class Valid, class Write>
auto owner(Valid valid, Write write) {
    return [=](const auto& item) {
        if (!valid(item)) return false;
        write(item);
        return true;
    };
}

// ############ entry.hpp
template<class Submit, class T>
bool handle(const T& item, const Submit& submit) {
    return submit(item);
}

// ############ assembly.hpp
// @to_implement Supply the rule and a private database writer.
template<class Valid, class Write>
auto assemble(Valid valid, Write write) {
    auto submit = owner(valid, write);
    return [submit](const auto& item) { return handle(item, submit); };
}
}
