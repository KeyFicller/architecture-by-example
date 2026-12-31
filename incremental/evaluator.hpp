#pragma once
#include <array>
#include <cstddef>
#include <functional>
#include <memory>
#include <optional>
#include <tuple>
#include <type_traits>
#include <unordered_set>
#include <utility>

namespace incremental {
using Visited = std::unordered_set<const void*>;

template<class T>
using Equal = std::function<bool(const T&, const T&)>;

template<class T>
class Node {
    Equal<T> equal;
    std::optional<T> value;
    std::size_t revision = 0;

protected:
    explicit Node(Equal<T> eq) : equal(std::move(eq)) {}
    virtual void refresh(Visited&) {}

    void commit(T result) {
        if (!value || !equal(*value, result)) {
            value = std::move(result);
            ++revision;
        }
    }

public:
    using Output = T;
    virtual ~Node() = default;
    std::size_t version() const { return revision; }

    const T& resolve(Visited& visited) {
        if (!visited.contains(this)) {
            refresh(visited);
            visited.insert(this);
        }
        return value.value();
    }

    T read() {
        Visited visited;
        return resolve(visited);
    }
};

template<class T>
struct Input final : Node<T> {
    explicit Input(T value, Equal<T> eq = std::equal_to<T>{})
        : Node<T>(std::move(eq)) { set(std::move(value)); }

    void set(T value) { this->commit(std::move(value)); }
};

template<class F, class... N>
using Result = std::decay_t<
    std::invoke_result_t<F, const typename N::Output&...>>;

template<class F, class... N>
class Derived final : public Node<Result<F, N...>> {
    using T = Result<F, N...>;
    using Versions = std::array<std::size_t, sizeof...(N)>;
    F compute;
    std::tuple<std::shared_ptr<N>...> inputs;
    std::optional<Versions> seen;

    void refresh(Visited& visited) override {
        std::apply([&](auto&... input) {
            auto values = std::tie(input->resolve(visited)...);
            Versions versions{input->version()...};
            if (seen && *seen == versions) return;

            this->commit(std::apply(compute, values));
            seen = versions;
        }, inputs);
    }

public:
    Derived(F fn, std::shared_ptr<N>... nodes,
            Equal<T> eq = std::equal_to<T>{})
        : Node<T>(std::move(eq)), compute(std::move(fn)),
          inputs(std::move(nodes)...) {}
};

template<class F, class... N>
auto derive(F fn, std::shared_ptr<N>... nodes) {
    return std::make_shared<Derived<F, N...>>(std::move(fn), nodes...);
}
} // namespace incremental

// TODO: Supply immutable inputs and pure functions for your graph.
// using namespace incremental;
// auto source = std::make_shared<Input<Value>>(initial);
// auto left = derive(computeLeft, source);
// auto right = derive(computeRight, source);
// auto merged = derive(merge, left, right);
// auto output = derive(finish, merged);
// output->read();
// source->set(updated);
// output->read();
