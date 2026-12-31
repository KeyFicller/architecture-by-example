#include "patterns/module_boundaries/boundary.hpp"
#include <cassert>

int main() {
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
