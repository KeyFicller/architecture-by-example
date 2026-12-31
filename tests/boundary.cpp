#include "patterns/module_boundaries/boundary.hpp"
#include <cassert>

int main() {
    using namespace boundaries;
    Progress saved{"run"};
    int attempts = 0, saves = 0;
    const std::vector<Command> plan{
        [&](const std::string& run, std::size_t i) {
            assert(run == "run" && i == 0);
            return ++attempts == 1 ? Reply::unknown : Reply::confirmed;
        },
        [](const auto&, auto) { return Reply::rejected; },
        [](const auto&, auto) { throw std::logic_error("must not run"); return Reply::confirmed; }
    };
    auto save = [&](const Progress& p) { ++saves; saved = p; };
    for (int i = 0; i < 4; ++i) advance(saved, plan, save);
    assert(saved.blocked && saved.cursor == 1 && saves == 2 && attempts == 2);
}
