#pragma once
#include <deque>
#include <functional>
#include <memory>
#include <utility>

namespace event_loop {
// ############ io.hpp
using Task = std::function<void()>;
// @to_implement Start I/O without blocking. Deliver wake on the loop thread.
using Start = std::function<void(Task wake)>;

// ############ loop.hpp
class Loop {
public:
    using Task = event_loop::Task;
    using Start = event_loop::Start;

    void post(Task task) {
        ready.push_back(std::move(task));
    }

    void wait_for(Start start, Task resume) {
        auto pending = std::make_shared<Task>(std::move(resume));
        start([this, pending] {
            if (*pending) post(std::exchange(*pending, Task{}));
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
}
