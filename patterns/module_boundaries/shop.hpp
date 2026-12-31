#pragma once
#include <functional>
#include <string>

namespace identity {
struct Shop {
    std::string id, name;
};

inline Shop rename(const Shop& shop, const std::string& name,
                   const std::function<void(const Shop&)>& notify) {
    Shop updated{shop.id, name};
    notify(updated);
    return updated;
}
} // namespace identity
