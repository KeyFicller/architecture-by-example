#pragma once
#include "checkout/total.hpp"
#include "core/value.hpp"
#include "pricing/api.hpp"
#include <utility>

namespace app {
inline pricing::Quote assemble(pricing::Quote delivery, pricing::Rules rules) {
    // Bind adapters at startup, outside the shared foundation.
    auto tax = pricing::make_quote(std::move(rules));
    return [delivery = std::move(delivery), tax = std::move(tax)]
           (const core::Request& request) {
        return checkout::total(request, delivery, tax);
    };
}

// Supply your delivery adapter and region-specific rules here.
// auto run = app::assemble(delivery, rules);
} // namespace app
