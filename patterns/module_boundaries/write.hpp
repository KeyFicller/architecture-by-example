#pragma once
#include "contract.hpp"

namespace core {
template<class Sink>
void write(const Read& read, const std::string& key, Sink sink) {
    sink(read(key));
}
}
