#pragma once
#include <functional>
#include <set>
#include <string>
#include <utility>

namespace boundaries {
// Wire once inside the owning module. Export only the returned query.
template<class Load, class Policy>
auto make_query(Load load, Policy policy) {
    return [load = std::move(load), policy = std::move(policy)](const auto& key) -> bool {
        return std::invoke(policy, std::invoke(load, key));
    };
}

// Build-time check. Resolve ownership and visibility from package metadata.
struct Symbol {
    std::string owner;
    bool is_public;
};

inline bool allowed(const std::string& source, const Symbol& target,
                    const std::set<std::string>& dependencies) {
    if (source == target.owner) return true;
    return target.is_public && dependencies.count(target.owner) != 0;
}
} // namespace boundaries

// TODO: Bind load and policy in the owner; pass the same query to each caller.
// auto query = boundaries::make_query(load, policy);
// TODO: In CI, check every resolved import against the source's manifest.
// if (!boundaries::allowed(source, symbol, manifest.at(source))) report(symbol);
