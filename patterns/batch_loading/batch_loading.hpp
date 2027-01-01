#pragma once
#include <algorithm>
#include <cstddef>
#include <functional>
#include <optional>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace batching {
// ############ contract.hpp
// @to_implement FetchMany reads one batch. Omit missing keys.
template<class K, class V>
using FetchMany = std::function<std::unordered_map<K, V>(const std::vector<K>&)>;

// ############ loader.hpp
template<class K, class V>
std::vector<std::optional<V>> load(
    const std::vector<K>& keys, std::size_t limit, const FetchMany<K, V>& fetch_many) {
    if (!limit) throw std::invalid_argument("limit must be positive");
    std::unordered_set<K> seen;
    std::vector<K> unique;
    for (const auto& key : keys)
        if (seen.insert(key).second) unique.push_back(key);

    std::unordered_map<K, V> found;
    for (auto first = unique.begin(); first != unique.end();) {
        auto last = first + std::min<std::size_t>(limit, unique.end() - first);
        found.merge(fetch_many(std::vector<K>(first, last)));
        first = last;
    }

    std::vector<std::optional<V>> result(keys.size());
    for (std::size_t i = 0; i < keys.size(); ++i)
        if (auto it = found.find(keys[i]); it != found.end()) result[i] = it->second;
    return result;
}
}
