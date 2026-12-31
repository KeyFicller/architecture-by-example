#include "event_loop/loop.hpp"
#include "incremental/evaluator.hpp"
#include "scheduling/work_stealing.hpp"
#include <algorithm>
#include <atomic>
#include <cassert>
#include <memory>
#include <thread>
#include <utility>

void change_pruning() {
    using Pair = std::pair<int, int>;
    auto input = std::make_shared<incremental::Input<Pair>>(Pair{3, 1});
    auto left = incremental::derive([](Pair p) { return p.first; }, input);
    auto right = incremental::derive([](Pair p) { return p.second; }, input);
    int merges = 0, finishes = 0;
    auto merged = incremental::derive([&](int a, int b) {
        ++merges;
        return std::max(a, b);
    }, left, right);
    auto output = incremental::derive([&](int value) {
        ++finishes;
        return value * 2;
    }, merged);

    assert(output->read() == 6);
    input->set({3, 2});
    assert(output->read() == 6 && merges == 2 && finishes == 1);
    input->set({3, 4});
    assert(output->read() == 8 && merges == 3 && finishes == 2);
    assert(output->read() == 8 && merges == 3 && finishes == 2);
}

void work_stealing() {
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

void wait_and_resume() {
    event_loop::Loop loop;
    event_loop::Loop::Task wake;
    int result = 0;
    loop.post([&] {
        loop.wait_for([&](auto notify) { wake = std::move(notify); },
                      [&] { result = result * 10 + 1; });
    });
    loop.post([&] { result = 2; });
    assert(loop.run_one() && wake);
    assert(loop.run_one() && result == 2);
    assert(!loop.run_one());

    auto copy = wake;
    wake();
    copy();
    assert(result == 2);
    assert(loop.run_one() && result == 21);
    assert(!loop.run_one());

    loop.wait_for([](auto notify) { notify(); }, [&] { result = 3; });
    assert(result == 21);
    assert(loop.run_one() && result == 3);
}

int main() {
    change_pruning();
    work_stealing();
    wait_and_resume();
}
