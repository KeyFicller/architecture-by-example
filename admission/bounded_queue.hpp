#pragma once
#include <cstddef>
#include <deque>
#include <mutex>
#include <optional>
#include <stdexcept>
#include <type_traits>
#include <utility>

namespace admission {

template<class T>
class BoundedQueue {
    static_assert(std::is_nothrow_move_constructible_v<T>);
    const std::size_t limit;
    std::deque<T> items;
    std::mutex mutex;

public:
    explicit BoundedQueue(std::ptrdiff_t capacity)
        : limit(static_cast<std::size_t>(capacity)) {
        if (capacity < 1) throw std::invalid_argument("Expected positive capacity");
    }

    // On refusal, the caller still owns the item.
    template<class U>
    bool offer(U&& item) {
        std::lock_guard lock(mutex);
        if (items.size() >= limit) return false;
        items.emplace_back(std::forward<U>(item));
        return true;
    }

    std::optional<T> take() {
        std::lock_guard lock(mutex);
        if (items.empty()) return std::nullopt;
        T item = std::move(items.front());
        items.pop_front();
        return item;
    }
};

} // namespace admission

// TODO: Choose a task handle, capacity and overload policy.
// admission::BoundedQueue<Task> queue(capacity);
// Producer: if (!queue.offer(std::move(task))) reject(task);
// Worker: if (auto next = queue.take()) process(std::move(*next));
