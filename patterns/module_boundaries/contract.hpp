#pragma once
#include <functional>
#include <string>

namespace core {
// A successful read returns the complete value, including an empty one.
// std::string carries raw bytes, including embedded nulls.
using Read = std::function<std::string(const std::string&)>;
}
