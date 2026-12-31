#pragma once
#include <deque>
#include <functional>
#include <memory>
#include <utility>

namespace event_loop {

// All callbacks run on the loop thread. The loop must outlive them.
class Loop {
public:
    using Task = std::function<void()>;
    using Start = std::function<void(Task)>;

    void post(Task task) {
        ready.push_back(std::move(task));
    }

    void wait_for(Start start, Task resume) {
        // Copies of the same wake callback share one continuation.
        auto pending = std::make_shared<Task>(std::move(resume));
        start([this, pending] {
            if (!*pending) return;
            post(std::exchange(*pending, Task{}));
        });
    }

    bool run_one() {
        if (ready.empty()) return false;
        auto task = std::move(ready.front());
        ready.pop_front();
        task();
        return true;
    }

private:
    std::deque<Task> ready;
};

} // namespace event_loop

// TODO: Supply a nonblocking start(wake) and the remaining work.
// event_loop::Loop loop;
// loop.post([&] { loop.wait_for(start, resume); });
// loop.post(other);
// On each host turn, deliver events and call loop.run_one().
// If it returns false, wait for an event before trying again.
