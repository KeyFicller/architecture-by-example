#include "patterns/module_boundaries/app.hpp"
#include "patterns/module_boundaries/boundary.hpp"
#include <cassert>

int main() {
    const core::Request request{100, "A"};
    auto delivery = [](const core::Request&) { return 8; };
    auto flat = [](const core::Request& q) { return q.amount / 10; };
    auto run_order = app::assemble(delivery, {
        {"A", [](core::Amount n) { return n / 10; }},
        {"B", [](core::Amount n) { return n / 5; }}
    });
    assert(run_order(request) == checkout::total(request, delivery, flat));
    assert(run_order(request) == 118 && run_order({100, "B"}) == 128);

    using namespace boundaries;
    Graph deps{{"app", {"api"}}, {"api", {"base"}}, {"base", {}}, {"unused", {}}};
    auto run = [](const std::string& root, const Packages& loaded) {
        return root == "app" && loaded == Packages{"app", "api", "base"};
    };
    assert(verify("app", deps, {{"app", "api", true}}, run) == Result::pass);
    assert(verify("app", deps, {{"app", "base", true}}, run) == Result::undeclared);
    assert(verify("app", deps, {{"api", "base", false}}, run) == Result::private_symbol);
    assert(verify("base", deps, {}, run) == Result::isolation);
}
