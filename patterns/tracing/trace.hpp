#pragma once
#include <chrono>
#include <functional>
#include <string>

namespace tracing {
// ############ context.hpp
using Clock = std::chrono::steady_clock;
struct Context { std::string trace, id; };
struct Span {
    Context current;
    std::string parent, name;
    Clock::duration elapsed;
    bool failed;
};

// ############ scope.hpp
// @to_implement Export completed spans without throwing.
using Emit = std::function<void(Span)>;

template<class Work>
void observe(Context caller, std::string id, std::string name, Emit emit, Work work) {
    Context current{caller.trace, id};
    auto start = Clock::now();
    auto finish = [&](bool failed) {
        emit({current, caller.id, name, Clock::now() - start, failed});
    };
    try {
        work(current);
    } catch (...) {
        finish(true);
        throw;
    }
    finish(false);
}
}
