#pragma once
#include <algorithm>
#include <functional>
#include <stdexcept>
#include <string>
#include <vector>

namespace rg {
using Id = int;
struct Pass {
    std::string name;
    std::vector<Id> reads;  // Each pass produces one immutable image, named by pass ID.
};
struct Plan {
    std::vector<Id> order;
    std::vector<int> last, slot;
    int count = 0;
};

inline Plan compile(const std::vector<Pass>& graph, Id target, bool reuse) {
    const int n = static_cast<int>(graph.size());
    if (target < 0 || target >= n) throw std::out_of_range("bad target");
    Plan p;
    // Walk backwards from the requested image. Append each producer before its readers.
    enum Mark { unseen, visiting, done };
    std::vector<Mark> state(n, unseen);
    std::function<void(Id)> visit = [&](Id id) {
        if (id < 0 || id >= n) throw std::out_of_range("missing producer");
        if (state[id] == visiting) throw std::logic_error("cycle");
        if (state[id] == done) return;
        state[id] = visiting;
        for (Id input : graph[id].reads) visit(input);
        state[id] = done;
        p.order.push_back(id);
    };
    visit(target);

    // Lifetimes include the last reading pass. A pass cannot overwrite its own inputs.
    p.last.assign(n, -1);
    for (int t = 0; t < static_cast<int>(p.order.size()); ++t) {
        Id id = p.order[t];
        p.last[id] = t;
        for (Id input : graph[id].reads) p.last[input] = t;
    }
    p.slot.assign(n, -1);
    std::vector<int> busyThrough;
    for (int t = 0; t < static_cast<int>(p.order.size()); ++t) {
        Id id = p.order[t];
        int s = 0;
        if (reuse) while (s < p.count && busyThrough[s] >= t) ++s;
        else s = p.count;
        if (s == p.count) {
            busyThrough.push_back(-1);
            ++p.count;
        }
        busyThrough[s] = p.last[id];
        p.slot[id] = s;
    }
    return p;
}
} // namespace rg
