#pragma once
#include "../core/value.hpp"
#include "../pricing/api.hpp"

namespace checkout {
// The input amounts and their sum must fit in core::Amount.
inline core::Amount total(const core::Request& request,
                          const pricing::Quote& delivery,
                          const pricing::Quote& tax) {
    // Only values cross the boundary. Neither quote calls Checkout.
    const auto shipping = delivery(request);
    const auto taxes = tax(request);
    return request.amount + shipping + taxes;
}
} // namespace checkout
