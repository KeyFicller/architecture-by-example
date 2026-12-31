#include "patterns/paged_allocation/page_pool.hpp"
#include <cassert>
#include <stdexcept>
#include <vector>

int main() {
    for (const auto& layout : {std::vector<int>{1, 3, 5, 7}, std::vector<int>{1, 2, 3, 4}}) {
        paging::PagePool<int> pool(8);
        for (int i = 0; i < 8; ++i) {
            assert(pool.allocate(i, 1));
            assert(pool.frame(i, 0) == static_cast<std::size_t>(i));
        }
        for (auto it = layout.rbegin(); it != layout.rend(); ++it) {
            assert(pool.release(*it));
        }
        assert(!pool.allocate(8, 5));
        assert(pool.allocate(8, 3));
        assert(!pool.allocate(8, 1));
        for (int i = 0; i < 3; ++i) {
            assert(pool.frame(8, i) == static_cast<std::size_t>(layout[i]));
        }
        try { pool.frame(8, 3); assert(false); }
        catch (const std::out_of_range&) {}
        assert(pool.allocate(9, 1));
        assert(pool.frame(9, 0) == static_cast<std::size_t>(layout[3]));
        assert(!pool.allocate(10, 1));
        assert(pool.release(8));
        assert(!pool.release(8));
        assert(pool.allocate(10, 3));
        assert(!pool.allocate(11, 1));
    }
}
