#pragma once
#include <cstdint>
#include <string>

namespace core {
using Amount = std::int64_t;  // Integer minor units, in one currency.
struct Request {
    Amount amount;
    std::string region;
};
} // namespace core
