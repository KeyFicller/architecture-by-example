#pragma once
#include "../forms.hpp"
#include "../shop.hpp"

namespace admin {
inline std::string settings(const identity::Shop& shop) {
    return forms::heading(shop) + " / Checkout";
}
} // namespace admin
