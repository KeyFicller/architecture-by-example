#include "patterns/change_pruning/evaluator.hpp"
#include <cassert>

int main() {
    using namespace incremental;
    int a = 0, b = 0, c = 0, links = 0;
    Evaluator<int> graph([&](const auto& key, const auto& get) {
        if (key == "A") { ++a; return get("shared") / 10; }
        if (key == "B") { ++b; return get("shared") / 100; }
        if (key == "C") { ++c; return get("private"); }
        if (key == "link") { ++links; return get("A")+get("B")+get("C"); }
        if (key == "choice") return get("switch") ? get("new") : get("old");
        return get(key);
    });
    graph.set("shared", 10);
    graph.set("private", 1);
    assert(graph.read("link") == 2 && links == 1);
    graph.set("shared", 11);
    assert(graph.read("link") == 2 && links == 1);
    graph.set("shared", 20);
    assert(graph.read("link") == 3 && links == 2);
    assert(a == 3 && b == 3 && c == 1);
    graph.set("switch", 0);
    graph.set("old", 1);
    graph.set("new", 1);
    assert(graph.read("choice") == 1);
    graph.set("switch", 1);
    assert(graph.read("choice") == 1);
    graph.set("new", 2);
    assert(graph.read("choice") == 2);
    try { graph.read("cycle"); assert(false); } catch (const std::logic_error&) {}
}
