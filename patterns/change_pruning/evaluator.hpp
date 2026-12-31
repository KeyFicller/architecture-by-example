#pragma once
#include <cstddef>
#include <functional>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace incremental {
// Single-threaded. Use disjoint input and rule keys and immutable values.
template<class T>
class Evaluator {
    using Key = std::string;
    using Read = std::function<T(const Key&)>;
    using Rule = std::function<T(const Key&, const Read&)>;
    using Equal = std::function<bool(const T&, const T&)>;
    using Reads = std::vector<std::pair<Key, std::size_t>>;
    struct Entry {
        T value;
        std::size_t version = 1;
        Reads seen;
        std::set<Key> users;
        bool dirty = false;
        explicit Entry(T v) : value(std::move(v)) {}
    };
    Rule compute;
    Equal equal;
    std::map<Key, Entry> graph;
    std::set<Key> active;

public:
    explicit Evaluator(Rule rule, Equal eq = std::equal_to<T>{})
        : compute(std::move(rule)), equal(std::move(eq)) {}

    void set(const Key& key, T value) {
        if (!active.empty()) throw std::logic_error("update between evaluations");
        auto [it, added] = graph.try_emplace(key, std::move(value));
        auto& node = it->second;
        if (added || equal(node.value, value)) return;
        node.value = std::move(value);
        ++node.version;
        std::vector<Key> pending(node.users.begin(), node.users.end());
        while (!pending.empty()) {
            auto& user = graph.at(pending.back());
            pending.pop_back();
            if (!user.dirty) {
                user.dirty = true;
                pending.insert(pending.end(), user.users.begin(), user.users.end());
            }
        }
    }

    T read(const Key& key) {
        auto it = graph.find(key);
        if (it != graph.end() && !it->second.dirty) return it->second.value;
        if (!active.insert(key).second) throw std::logic_error("cycle at " + key);
        struct Guard {
            std::set<Key>& active;
            const Key& key;
            ~Guard() { active.erase(key); }
        } guard{active, key};

        if (it != graph.end()) {
            bool valid = true;
            for (const auto& [dep, version] : it->second.seen) {
                read(dep);
                if (graph.at(dep).version != version) {
                    valid = false;
                    break;
                }
            }
            if (valid) {
                it->second.dirty = false;
                return it->second.value;
            }
        }

        Reads seen;
        auto get = [&](const Key& dep) {
            T result = read(dep);
            seen.emplace_back(dep, graph.at(dep).version);
            return result;
        };
        T value = compute(key, get);
        auto [pos, added] = graph.try_emplace(key, std::move(value));
        auto& node = pos->second;
        if (!added && !equal(node.value, value)) {
            node.value = std::move(value);
            ++node.version;
        }

        // Even equal results may now depend on different inputs.
        for (const auto& item : node.seen) graph.at(item.first).users.erase(key);
        for (const auto& item : seen) graph.at(item.first).users.insert(key);
        node.seen = std::move(seen);
        node.dirty = false;
        return node.value;
    }
};
} // namespace incremental

// TODO: Dispatch compute(key, get) to your rules. Read all inputs via get.
// incremental::Evaluator<Value> graph(compute);
// graph.set(inputKey, initial);
// graph.read(target);
// graph.set(inputKey, updated);
// graph.read(target);
