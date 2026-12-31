#pragma once
#include <cstddef>
#include <stdexcept>
#include <unordered_map>
#include <vector>

namespace paging {

// Serialize access. The caller owns the fixed-size backing frames.
template<class Key>
class PagePool {
    using Index = std::size_t;
    std::vector<Index> free;
    std::unordered_map<Key, std::vector<Index>> tables;

public:
    explicit PagePool(std::ptrdiff_t capacity) {
        if (capacity < 1) throw std::invalid_argument("Expected a positive frame count");
        free.reserve(capacity);
        while (capacity > 0) free.push_back(--capacity);
    }

    bool allocate(const Key& key, std::ptrdiff_t count) {
        if (count < 1) throw std::invalid_argument("Expected a positive page count");
        if (static_cast<Index>(count) > free.size()) return false;

        auto [it, inserted] = tables.try_emplace(key, count);
        if (!inserted) return false;
        for (auto& frame : it->second) {
            frame = free.back();
            free.pop_back();
        }
        return true;
    }

    Index frame(const Key& key, Index page) const {
        return tables.at(key).at(page);
    }

    bool release(const Key& key) {
        auto it = tables.find(key);
        if (it == tables.end()) return false;
        const auto& table = it->second;
        free.insert(free.end(), table.begin(), table.end());
        tables.erase(it);
        return true;
    }
};

} // namespace paging

// TODO: Supply fixed-size storage and a unique key per live object.
// paging::PagePool<Key> pool(storage.size());
// if (pool.allocate(key, pagesNeeded)) {
//     // Tie release(key) to the object's lifetime, including error paths.
//     use(storage[pool.frame(key, page)]);
//     pool.release(key);
// }
