#pragma once
#include "shop.hpp"

namespace inventory {
// Supply a stock lookup keyed by shop ID and item ID.
using Lookup = std::function<int(const std::string&, const std::string&)>;

inline bool available(const identity::Shop& shop, const std::string& item,
                      const Lookup& lookup) {
    return lookup(shop.id, item) > 0;
}
} // namespace inventory
