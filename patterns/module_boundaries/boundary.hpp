#pragma once
#include <map>
#include <set>
#include <string>
#include <vector>

namespace boundaries {
using Packages = std::set<std::string>;
using Graph = std::map<std::string, Packages>;
struct Reference {
    std::string source, target;
    bool exported;  // Visibility of the symbol in the target package.
};
enum class Result { undeclared, private_symbol, isolation, pass };

// Run after validating the package manifests form a DAG.
template<class BootAndTest>
Result verify(const std::string& root, const Graph& deps,
              const std::vector<Reference>& refs, BootAndTest boot_and_test) {
    Packages loaded;
    std::vector<std::string> pending{root};
    while (!pending.empty()) {
        const auto pkg = pending.back();
        pending.pop_back();
        if (!loaded.insert(pkg).second) continue;
        const auto& direct = deps.at(pkg);
        pending.insert(pending.end(), direct.begin(), direct.end());
    }

    for (const auto& ref : refs) {
        if (!loaded.count(ref.source) || ref.source == ref.target) continue;
        if (!deps.at(ref.source).count(ref.target)) return Result::undeclared;
        if (!ref.exported) return Result::private_symbol;
    }

    return boot_and_test(root, loaded) ? Result::pass : Result::isolation;
}

// Supply resolved references from your build tools. Run the callback in
// a fresh process with only the listed packages and external libraries.
} // namespace boundaries
