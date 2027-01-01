#pragma once
#include "contract.hpp"
#include "source.hpp"

namespace adapter {
inline core::Read adapt(driver::Fetch fetch) {
    return [fetch](const std::string& key) {
        std::string value;
        for (const auto& chunk : fetch(key)) value.append(chunk);
        return value;
    };
}
}
