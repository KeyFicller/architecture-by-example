#pragma once
#include "../core/value.hpp"
#include <functional>
#include <map>
#include <utility>

namespace pricing {
using Rule = std::function<core::Amount(core::Amount)>;
using Rules = std::map<std::string, Rule>;
using Quote = std::function<core::Amount(const core::Request&)>;

inline Quote make_quote(Rules rules) {
    // Keep the lookup private. Replace it here to change storage.
    return [by_region = std::move(rules)](const core::Request& request) {
        const auto& rule = by_region.at(request.region);
        return rule(request.amount);
    };
}
} // namespace pricing
