#pragma once
#include "../inventory.hpp"
#include "../shop.hpp"

namespace buyer {
inline bool can_start(const identity::Shop& shop, const std::string& item,
                      const inventory::Lookup& lookup) {
    // Preflight only. Reserve inventory when placing the order.
    return inventory::available(shop, item, lookup);
}
} // namespace buyer
