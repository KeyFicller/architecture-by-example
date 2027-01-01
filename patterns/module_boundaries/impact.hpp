#pragma once
#include <map>
#include <set>
#include <string>
#include <vector>

namespace boundaries {
inline std::set<std::string> impact(
    const std::map<std::string, std::set<std::string>>& deps,
    const std::string& changed) {
    std::map<std::string, std::set<std::string>> callers;
    for (const auto& entry : deps) callers[entry.first] = {};
    for (const auto& entry : deps)
        for (const auto& target : entry.second)
            callers.at(target).insert(entry.first);

    std::set<std::string> affected{changed};
    std::vector<std::string> pending{changed};
    while (!pending.empty()) {
        const auto current = pending.back();
        pending.pop_back();
        for (const auto& caller : callers.at(current)) {
            if (affected.insert(caller).second) pending.push_back(caller);
        }
    }
    return affected;
}
}
