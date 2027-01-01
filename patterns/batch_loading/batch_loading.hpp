#pragma once
#include <algorithm>
#include <cstddef>
#include <functional>
#include <optional>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>

// ############ contract.hpp
namespace batching {
// Bind one access scope. Omit absent keys and throw on failure.
template<class K, class V>
using FetchMany = std::function<
    std::unordered_map<K, V>(const std::vector<K>&)>;
}

// ############ loader.hpp
namespace batching {
template<class K, class V>
std::vector<std::optional<V>> load(
    const std::vector<K>& keys, std::size_t limit, const FetchMany<K, V>& fetch_many) {
    if (!limit) throw std::invalid_argument("limit must be positive");

    std::unordered_set<K> seen;
    std::vector<K> unique;
    for (const auto& key : keys)
        if (seen.insert(key).second) unique.push_back(key);

    std::unordered_map<K, V> found;
    for (std::size_t start = 0; start < unique.size();) {
        auto end = start + std::min(limit, unique.size() - start);
        std::vector<K> batch(unique.begin() + start, unique.begin() + end);
        found.merge(fetch_many(batch));
        start = end;
    }

    std::vector<std::optional<V>> result;
    for (const auto& key : keys) {
        auto it = found.find(key);
        if (it == found.end()) result.emplace_back(std::nullopt);
        else result.emplace_back(it->second);
    }
    return result;
}
}
