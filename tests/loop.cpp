#include "patterns/event_loop/loop.hpp"
#include <cassert>
#include <initializer_list>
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

    auto first = loop.wait_for([](auto notify) { notify(); }, [] { assert(false); });
    auto second = loop.wait_for([&](auto notify) { wake = notify; }, [] { assert(false); });
    event_loop::cancel_group({first, second});
    wake();
    assert(loop.run_one() && !loop.run_one());

    for (bool queued : {false, true}) {
        auto cancel = loop.wait_for([&](auto notify) { wake = notify; },
                                    [&] { assert(false); });
        if (queued) wake();
        cancel();
        cancel();
        wake();
        assert(loop.run_one() == queued);
        assert(!loop.run_one());
    }
}
