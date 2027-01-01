#include "patterns/tracing/trace.hpp"
#include <cassert>
#include <stdexcept>
#include <vector>

int main() {
    using namespace tracing;
    std::vector<Span> spans;
    auto emit = [&](Span span) { spans.push_back(span); };
    try {
        observe({"X", ""}, "1", "A", emit, [&](Context ctx) {
            observe(ctx, "2", "B", emit, [](Context) { throw std::runtime_error("B"); });
        });
        assert(false);
    } catch (const std::runtime_error&) {}
    observe({"Y", ""}, "1", "A", emit, [](Context) {});
    assert(spans.size() == 3);
    const auto index = rebuild(spans);
    assert(index.at({"X", "1"}).front().name == "B");
    assert(index.at({"X", ""}).front().failed);
    assert(!index.at({"Y", ""}).front().failed);
    assert(!index.count({"Y", "1"}));
    assert(spans[0].parent == spans[1].current.id && spans[1].parent.empty());
    assert(spans[0].current.trace == "X" && spans[0].failed && spans[1].failed);
    assert(spans[2].current.trace == "Y" && !spans[2].failed);
}
