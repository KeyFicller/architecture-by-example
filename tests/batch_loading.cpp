#include "patterns/batch_loading/batch_loading.hpp"
#include <cassert>

int main() {
    using namespace batching;
    std::vector<std::vector<int>> calls;
    FetchMany<int, int> fetch = [&](const std::vector<int>& keys) {
        calls.push_back(keys);
        std::unordered_map<int, int> rows;
        for (auto it = keys.rbegin(); it != keys.rend(); ++it)
            if (*it != 9) rows[*it] = *it * 10;
        return rows;
    };
    assert(load({}, 2, fetch).empty());
    auto values = load({7, 2, 7, 9, 2, 5}, 2, fetch);
    assert((calls == std::vector<std::vector<int>>{{7, 2}, {9, 5}}));
    assert((values == std::vector<std::optional<int>>{70, 20, 70, std::nullopt, 20, 50}));
    try {
        load({1}, 0, fetch);
        assert(false);
    } catch (const std::invalid_argument&) {}
    assert(calls.size() == 2);
}
