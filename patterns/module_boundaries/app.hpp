#pragma once
#include "checkout/buyer.hpp"
#include "checkout/settings.hpp"
#include "inventory.hpp"
#include "shop.hpp"

namespace app {
using identity::Shop;
struct Application {
    std::function<bool(const Shop&, const std::string&)> checkout;
    std::function<Shop(const Shop&, const std::string&)> change_name;
};

inline Application assemble(inventory::Lookup lookup,
                            std::function<void(std::string)> refresh) {
    auto notify = [refresh](const Shop& shop) {
        refresh(admin::settings(shop));
    };
    return {
        [lookup](const Shop& shop, const std::string& item) {
            return buyer::can_start(shop, item, lookup);
        },
        [notify](const Shop& shop, const std::string& name) {
            return identity::rename(shop, name, notify);
        }
    };
}
} // namespace app
