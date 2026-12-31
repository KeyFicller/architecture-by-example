#include "patterns/event_loop/loop.hpp"
#include <cassert>
#include <utility>

int main() {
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
