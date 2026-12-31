#pragma once
#include <cstddef>
#include <deque>
#include <mutex>
#include <optional>
#include <stdexcept>
#include <type_traits>
#include <utility>
#include <vector>

namespace scheduling {

template<class Task>
class ReadyQueues {
    static_assert(std::is_nothrow_move_constructible_v<Task>);

    enum class End { Front, Back };
    struct Queue {
        std::mutex mutex;
        std::deque<Task> ready;
    };

    std::vector<Queue> queues;

    static std::optional<Task> claim(Queue& queue, End end) {
        std::lock_guard lock(queue.mutex);
        auto& ready = queue.ready;
        if (ready.empty()) return std::nullopt;

        const bool local = end == End::Back;
        Task task = std::move(local ? ready.back() : ready.front());
        if (local) ready.pop_back();
        else ready.pop_front();
        return task;
    }

public:
    explicit ReadyQueues(std::size_t workers) : queues(workers) {
        if (!workers) throw std::invalid_argument("No workers");
    }

    void push(std::size_t owner, Task task) {
        auto& q = queues.at(owner);
        std::lock_guard lock(q.mutex);
        q.ready.push_back(std::move(task));
    }

    std::optional<Task> take(std::size_t worker) {
        auto local = claim(queues.at(worker), End::Back);
        if (local) return local;

        for (std::size_t i = 1; i < queues.size(); ++i) {
            auto& peer = queues[(worker + i) % queues.size()];
            auto stolen = claim(peer, End::Front);
            if (stolen) return stolen;
        }
        return std::nullopt;
    }
};

} // namespace scheduling

// TODO: Choose a movable task handle and a worker count.
// scheduling::ReadyQueues<Task> queues(workerCount);
// queues.push(owner, readyTask());
// if (auto task = queues.take(worker)) run(std::move(*task));
// else waitOrRetry(worker);
