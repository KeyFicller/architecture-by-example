#include "patterns/module_boundaries/module_boundaries.hpp"
#include <cassert>

int main() {
    auto fetch = [](const std::string& key) {
        return std::vector<std::string>{"a", "", key};
    };
    auto read = adapt(fetch);
    assert(run(fetch, "bc", 2) == "ab");
    assert(core::preview(read, "bc", 2) == "ab");
    assert(read("bc") == "abc");
    assert(read(std::string("\0b", 2)) == std::string("a\0b", 3));
    auto empty = adapt([](const std::string&) { return std::vector<std::string>{}; });
    assert(empty("key").empty());
}
