#include "patterns/bounded_queue/bounded_queue.hpp"
#include <atomic>
#include <cassert>
#include <memory>
#include <thread>
#include <utility>
#include <vector>

int main() {
    admission::BoundedQueue<std::unique_ptr<int>> queue(4);
    int next = 0;
    std::vector<int> completed, refused;
    for (int arrivals : {4, 4, 4, 0}) {
        for (int i = 0; i < arrivals; ++i) {
            auto request = std::make_unique<int>(next++);
            if (!queue.offer(std::move(request))) {
                assert(request);
                refused.push_back(*request);
            }
        }
        for (int i = 0; i < 2; ++i) {
            auto task = queue.take();
            assert(task);
            completed.push_back(**task);
        }
    }
    assert((completed == std::vector<int>{0, 1, 2, 3, 4, 5, 8, 9}));
    assert((refused == std::vector<int>{6, 7, 10, 11}));
    assert(!queue.take());

    admission::BoundedQueue<int> single(1);
    std::atomic<int> accepted{0};
    auto try_offer = [&] {
        if (single.offer(1)) ++accepted;
    };
    std::thread a(try_offer), b(try_offer);
    a.join();
    b.join();
    assert(accepted == 1 && single.take() == 1 && !single.take());
}
