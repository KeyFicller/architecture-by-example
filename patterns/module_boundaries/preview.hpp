#pragma once
#include "contract.hpp"

namespace core {
inline std::string preview(const Read& read, const std::string& key, std::size_t limit) {
    return read(key).substr(0, limit);
}
}
