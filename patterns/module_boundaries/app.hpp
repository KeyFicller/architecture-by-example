#pragma once
#include "adapter.hpp"
#include "contract.hpp"
#include "source.hpp"

namespace app {
inline core::Read assemble(driver::Fetch fetch) {
    // Bind at startup. Pass the resulting function to each consumer.
    return adapter::adapt(fetch);
}
}
