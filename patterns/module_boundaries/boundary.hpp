#pragma once
#include <cstddef>
#include <functional>
#include <stdexcept>
#include <string>
#include <vector>

namespace boundaries {
enum class Reply { confirmed, unknown, rejected };

struct Progress {
    std::string run;
    std::size_t cursor = 0;
    bool blocked = false;
};

// Each command is a public operation on one state owner.
// The owner must deduplicate (run, cursor) atomically with its own change.
using Command = std::function<Reply(const std::string&, std::size_t)>;
using Save = std::function<void(const Progress&)>;

// Only the coordinator knows which owner runs next.
inline Progress advance(Progress p, const std::vector<Command>& plan,
                        const Save& save) {
    if (p.cursor > plan.size()) throw std::out_of_range("invalid cursor");
    if (p.blocked || p.cursor == plan.size()) return p;

    const auto& command = plan[p.cursor];
    const auto reply = command(p.run, p.cursor);
    if (reply == Reply::unknown) return p;  // Reuse the same operation key.

    if (reply == Reply::confirmed) ++p.cursor;
    else p.blocked = true;
    save(p);
    return p;
}

// TODO: Persist initial progress and pin the plan and inputs per run.
// Under one writer per run, reload before each call, including after errors.
// advance(store.load(run), plan_for(run), save);
} // namespace boundaries
