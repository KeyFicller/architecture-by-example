#pragma once
#include <cstddef>
#include <functional>
#include <string>
#include <vector>

// ############ core.hpp
namespace core {
using Read = std::function<std::string(const std::string&)>;

inline std::string preview(const Read& read, const std::string& key, std::size_t limit) {
    return read(key).substr(0, limit);
}
}

// ############ adapter.hpp
// @to_implement Fetch returns the chunks for one key in order.
using Fetch = std::function<std::vector<std::string>(const std::string&)>;

inline core::Read adapt(Fetch fetch) {
    return [fetch](const std::string& key) {
        std::string value;
        for (const auto& chunk : fetch(key)) value += chunk;
        return value;
    };
}

// ############ app.hpp
inline std::string run(const Fetch& fetch, const std::string& key, std::size_t limit) {
    return core::preview(adapt(fetch), key, limit);
}
