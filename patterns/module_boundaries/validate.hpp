#pragma once
#include "contract.hpp"

namespace core {
template<class Accept>
bool validate(const Read& read, const std::string& key, Accept accept) {
    return accept(read(key));
}
}
