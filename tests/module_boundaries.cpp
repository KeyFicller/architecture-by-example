#include "patterns/module_boundaries/module_boundaries.hpp"
#include <cassert>

int main() {
    auto read = assemble([](const std::string& key) {
        return std::vector<std::string>{"a", "", key};
    });
    assert(core::preview(read, "bc", 2) == "ab");
    assert(read("bc") == "abc");
    assert(read(std::string("\0b", 2)) == std::string("a\0b", 3));
    auto empty = assemble([](const std::string&) { return std::vector<std::string>{}; });
    assert(empty("key").empty());
}
