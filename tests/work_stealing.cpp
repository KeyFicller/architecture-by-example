#include "patterns/work_stealing/work_stealing.hpp"
#include <atomic>
#include <cassert>
#include <memory>
#include <thread>

int main() {
    scheduling::ReadyQueues<std::unique_ptr<int>> queues(2);
    for (int i : {1, 2, 3}) queues.push(0, std::make_unique<int>(i));
    assert(**queues.take(0) == 3);
    assert(**queues.take(1) == 1);
    assert(**queues.take(1) == 2);
    assert(!queues.take(0));

    for (int i = 0; i < 100; ++i) {
        queues.push(0, std::make_unique<int>(i));
        std::atomic<bool> start{false};
        std::atomic<int> claims{0};
        auto run = [&](int worker) {
            while (!start.load()) std::this_thread::yield();
            if (auto task = queues.take(worker)) {
                assert(**task == i);
                ++claims;
            }
        };
        std::thread owner(run, 0), peer(run, 1);
        start = true;
        owner.join();
        peer.join();
        assert(claims == 1);
    }
}
