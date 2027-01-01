#include "patterns/module_boundaries/module_boundaries.hpp"
#include <cassert>

int main() {
    auto read = app::assemble([](const std::string& key) {
        return std::vector<std::string>{"a", "", key};
    });
    assert(core::preview(read, "bc", 2) == "ab");
    assert(core::validate(read, "bc", [](const std::string& s) { return s == "abc"; }));
    std::string result;
    core::write(read, "bc", [&](std::string value) { result = value; });
    assert(result == "abc");

    using namespace boundaries;
    auto model = packages();
    assert(model.size() == 6);
    assert((impact(model, "source") == Packages{"source", "adapter"}));
    model["contract"].insert("adapter");
    assert(impact(model, "source").size() == 6);
    Graph deps{{"app", {"api"}}, {"api", {"base"}}, {"base", {}}, {"unused", {}}};
    auto run = [](const std::string& root, const Packages& loaded) {
        return root == "app" && loaded == Packages{"app", "api", "base"};
    };
    assert(verify("app", deps, {{"app", "api", true}}, run) == Result::pass);
    assert(verify("app", deps, {{"app", "base", true}}, run) == Result::undeclared);
    assert(verify("app", deps, {{"api", "base", false}}, run) == Result::private_symbol);
    assert(verify("base", deps, {}, run) == Result::isolation);
}
