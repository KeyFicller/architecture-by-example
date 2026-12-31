#include "patterns/module_boundaries/app.hpp"
#include "patterns/module_boundaries/boundary.hpp"
#include <cassert>

int main() {
    std::string title;
    auto features = app::assemble(
        [](const std::string& id, const std::string& item) {
            return id == "1" && item == "a" ? 1 : 0;
        },
        [&](std::string value) { title = value; });
    const identity::Shop shop{"1", "Before"};
    assert(features.checkout(shop, "a"));
    assert(!features.checkout(shop, "b"));
    const auto updated = features.change_name(shop, "After");
    assert(title == "After / Checkout" && updated.id == shop.id);
    assert(shop.name == "Before" && features.checkout(updated, "a"));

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
