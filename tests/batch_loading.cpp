#include "patterns/batch_loading/batch_loading.hpp"
#include <cassert>
#include <chrono>
#include <stdexcept>

int main() {
    batching::Loader<int, int> loader;
    std::vector<std::vector<int>> calls;
    std::shared_future<std::optional<int>> late;
    auto fetch = [&](const std::vector<int>& keys) {
        calls.push_back(keys);
        if (calls.size() == 1) late = loader.read(1);
        return std::map<int, int>{{1, int(calls.size()) * 10}};
    };
    loader.flush(fetch);
    auto a = loader.read(1), b = loader.read(2), c = loader.read(1);
    assert(calls.empty() && a.wait_for(std::chrono::seconds(0)) == std::future_status::timeout);
    loader.flush(fetch);
    assert(a.get() == 10 && !b.get() && c.get() == 10);
    assert(late.wait_for(std::chrono::seconds(0)) == std::future_status::timeout);
    loader.flush(fetch);
    assert(late.get() == 20);
    assert((calls == std::vector<std::vector<int>>{{1, 2}, {1}}));

    auto x = loader.read(1), y = loader.read(2);
    loader.flush([](const auto&) -> std::map<int, int> { throw std::runtime_error("offline"); });
    for (auto result : {x, y}) {
        try { result.get(); assert(false); }
        catch (const std::runtime_error&) {}
    }
}
