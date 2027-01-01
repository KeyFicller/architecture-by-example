#include "patterns/rule_ownership/owner.hpp"
#include <cassert>
#include <initializer_list>

int main() {
    int written = 0;
    const auto submit = rules::owner(8, [&](int n) { written += n; });
    for (auto entry : {submit, submit}) {
        assert(!rules::handle(9, entry));
        assert(rules::handle(8, entry));
    }
    assert(written == 16);
    auto entry = rules::assemble(8, [&](int n) { written += n; });
    assert(!entry(9) && entry(8));
    assert(written == 24);
}
