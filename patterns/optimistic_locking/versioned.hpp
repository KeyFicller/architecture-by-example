#pragma once
#include <cstdint>
#include <mutex>

namespace optimistic {
// ############ store.hpp
template<class T> class Store {
    std::mutex guard;
    T value;
    std::uint64_t version = 0;
public:
    struct Snapshot { T value; std::uint64_t version; };
    explicit Store(T initial) : value(initial) {}

    Snapshot read() {
        std::lock_guard<std::mutex> lock(guard);
        return {value, version};
    }

    bool commit(std::uint64_t expected, T next) {
        std::lock_guard<std::mutex> lock(guard);
        if (version != expected) return false;
        value = next;
        ++version;
        return true;
    }
};

// ############ client.hpp
// @to_implement Supply a pure transformation of the snapshot value.
template<class T, class Change>
bool attempt(Store<T>& store, Change change) {
    auto snap = store.read();
    return store.commit(snap.version, change(snap.value));
}
}
