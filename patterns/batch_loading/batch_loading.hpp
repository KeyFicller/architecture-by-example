#pragma once
#include <exception>
#include <functional>
#include <future>
#include <map>
#include <optional>
#include <utility>
#include <vector>

namespace batching {
// ############ source.hpp
// @to_implement Fetch distinct keys. Omit missing keys.
template<class K, class V>
using FetchMany = std::function<std::map<K, V>(const std::vector<K>&)>;

// ############ loader.hpp
template<class K, class V>
class Loader {
    struct Slot {
        std::promise<std::optional<V>> result;
        std::shared_future<std::optional<V>> ticket = result.get_future().share();
    };
    std::map<K, Slot> pending;

public:
    auto read(const K& key) {
        return pending[key].ticket;
    }

    void flush(const FetchMany<K, V>& fetch_many) {
        if (pending.empty()) return;
        auto batch = std::exchange(pending, {});
        std::vector<K> keys;
        for (auto& [key, slot] : batch) keys.push_back(key);
        std::map<K, V> rows;
        try {
            rows = fetch_many(keys);
        } catch (...) {
            for (auto& [key, slot] : batch) slot.result.set_exception(std::current_exception());
            return;
        }
        for (auto& [key, slot] : batch) {
            auto it = rows.find(key);
            slot.result.set_value(it == rows.end() ? std::nullopt : std::optional<V>(it->second));
        }
    }
};
}
