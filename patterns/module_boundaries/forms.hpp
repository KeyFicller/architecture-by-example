#pragma once
#include "shop.hpp"

namespace forms {
inline std::string heading(const identity::Shop& shop) {
    // Return plain text for the admin form.
    return shop.name;
}
} // namespace forms
