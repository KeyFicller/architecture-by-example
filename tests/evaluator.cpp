#include "patterns/change_pruning/evaluator.hpp"
#include <algorithm>
#include <cassert>
#include <memory>
#include <utility>

int main() {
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
