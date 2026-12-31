#include "patterns/module_boundaries/boundary.hpp"
#include <cassert>

int main() {
    using namespace boundaries;
    const auto query = make_query([](int id) { return id == 42; },
                                  [](bool active) { return active; });
    assert(query(42) && !query(0));
    const Symbol api{"owner", true}, field{"owner", false};
    assert(allowed("owner", field, {}));
    assert(allowed("client", api, {"owner"}));
    assert(!allowed("client", api, {"other"}));
    assert(!allowed("client", field, {"owner"}));
}
