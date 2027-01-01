#pragma once
#include <cstddef>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

// ############ contract.hpp
namespace core {
// A successful read returns the complete value, including an empty one.
// std::string carries raw bytes, including embedded nulls.
using Read = std::function<std::string(const std::string&)>;
}

// ############ preview.hpp
namespace core {
inline std::string preview(const Read& read, const std::string& key, std::size_t limit) {
    return read(key).substr(0, limit);
}
}

// ############ validate.hpp
namespace core {
template<class Accept>
bool validate(const Read& read, const std::string& key, Accept accept) {
    return accept(read(key));
}
}

// ############ write.hpp
namespace core {
template<class Sink>
void write(const Read& read, const std::string& key, Sink sink) {
    sink(read(key));
}
}

// ############ source.hpp
namespace driver {
// Supply the native driver here. Chunks arrive in order.
using Fetch = std::function<std::vector<std::string>(const std::string&)>;
}

// ############ adapter.hpp
namespace adapter {
inline core::Read adapt(driver::Fetch fetch) {
    return [fetch](const std::string& key) {
        std::string value;
        for (const auto& chunk : fetch(key)) value.append(chunk);
        return value;
    };
}
}

// ############ app.hpp
namespace app {
inline core::Read assemble(driver::Fetch fetch) {
    // Bind at startup. Pass the resulting function to each consumer.
    return adapter::adapt(fetch);
}
}

// ############ packages.hpp
namespace boundaries {
using Packages = std::set<std::string>;
using Graph = std::map<std::string, Packages>;

inline Graph packages() {
    return {
        {"preview", {"contract"}},
        {"validate", {"contract"}},
        {"write", {"contract"}},
        {"contract", {}},
        {"adapter", {"contract", "source"}},
        {"source", {}},
    };
}
}

// ############ impact.hpp
namespace boundaries {
inline Packages impact(const Graph& deps, const std::string& changed) {
    Graph callers;
    for (const auto& entry : deps) callers[entry.first] = {};
    for (const auto& entry : deps)
        for (const auto& target : entry.second)
            callers.at(target).insert(entry.first);

    Packages affected{changed};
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

// ############ boundary.hpp
namespace boundaries {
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
