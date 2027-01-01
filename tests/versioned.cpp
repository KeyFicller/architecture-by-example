#include "patterns/optimistic_locking/versioned.hpp"
#include <cassert>
#include <thread>

int main() {
    optimistic::Store<int> store(0);
    auto a = store.read(), b = store.read();
    bool first, second;
    std::thread one([&] { first = store.commit(a.version, a.value + 1); });
    std::thread two([&] { second = store.commit(b.version, b.value + 1); });
    one.join();
    two.join();
    assert(first != second);
    assert(optimistic::attempt(store, [](int n) { return n + 1; }));
    auto result = store.read();
    assert(result.value == 2 && result.version == 2);
}
