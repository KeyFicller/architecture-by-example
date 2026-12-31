#include "graph.hpp"
#include "pixels.hpp"
#include <array>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
using namespace art;
using namespace rg;

enum { Scene, Edges, Bright, Blur, Combine, Film, N };
const std::vector<Pass> passes = {
    {"Scene", {}}, {"Edges", {Scene}}, {"Bright", {Scene}},
    {"Blur", {Bright}}, {"Combine", {Scene, Blur}}, {"Film", {Combine}}
};

// Reference implementation: produce everything and keep every intermediate.
std::vector<Image> eager() {
    std::vector<Image> a(N, Image(W*H));
    scene(a[Scene]);
    edges(a[Edges], a[Scene]);
    bright(a[Bright], a[Scene]);
    blur(a[Blur], a[Bright]);
    combine(a[Combine], a[Scene], a[Blur]);
    film(a[Film], a[Combine]);
    return a;
}

void check(bool ok) {
    if (!ok) throw std::runtime_error("render graph invariant failed");
}
void execute(const Plan& plan, const std::vector<Image>& reference) {
    std::vector<Image> pool(plan.count);
    for (auto& image : pool) image.resize(W*H);
    for (Id id : plan.order) {
        Image& out = pool.at(plan.slot.at(id));
        auto input = [&](int index) -> const Image& {
            Id producer = passes.at(id).reads.at(index);
            check(plan.slot.at(producer) != plan.slot.at(id));
            return pool.at(plan.slot.at(producer));
        };
        switch (id) {
            case Scene: scene(out); break;
            case Edges: edges(out,input(0)); break;
            case Bright: bright(out,input(0)); break;
            case Blur: blur(out,input(0)); break;
            case Combine: combine(out,input(0),input(1)); break;
            case Film: film(out,input(0)); break;
        }
        check(out == reference.at(id)); // Full pixel comparison before the next reuse.
    }
}

void testCompiler() {
    auto p = compile(passes,Film,true);
    check(p.count == 3 && p.slot[Edges] == -1 && p.last[Scene] == 3);
    check(compile(passes,Edges,true).order == std::vector<Id>{Scene,Edges});
    auto diamond = compile({{"end",{1,2}},{"left",{3}},{"right",{3}},{"start",{}}},0,true);
    check(diamond.order == std::vector<Id>{3,1,2,0} && diamond.count == 3);
    try { compile({{"a",{1}},{"b",{0}}},0,true); check(false); }
    catch (const std::logic_error&) {}
    try { compile({{"a",{1}}},0,true); check(false); }
    catch (const std::out_of_range&) {}
}

void list(const std::vector<int>& ids) {
    std::cout << '[';
    for (size_t i=0;i<ids.size();++i) std::cout << (i ? "," : "") << ids[i];
    std::cout << ']';
}

int main(int argc, char** argv) {
    testCompiler();
    const auto reference = eager();
    std::cout << "{\"width\":" << W << ",\"height\":" << H << ",\"passes\":[";
    for (Id i=0;i<N;++i) {
        if (argc>1) {
            std::ofstream f(std::filesystem::path(argv[1])/(passes[i].name+".rgb"),std::ios::binary);
            f.exceptions(std::ios::badbit | std::ios::failbit);
            f.write(reinterpret_cast<const char*>(reference[i].data()),W*H*sizeof(RGB));
        }
        std::cout << (i?",":"") << "{\"name\":\"" << passes[i].name << "\",\"reads\":";
        list(passes[i].reads);
        std::cout << "}";
    }
    std::cout << "],\"plans\":[";
    for (Id target=0;target<N;++target) {
        std::cout << (target?",[":"[");
        for (bool reuse : {false,true}) {
            auto p = compile(passes,target,reuse);
            execute(p,reference);
            std::cout << (reuse?",":"") << "{\"count\":" << p.count << ",\"order\":";
            list(p.order);
            std::cout << ",\"last\":"; list(p.last);
            std::cout << ",\"slot\":"; list(p.slot);
            std::cout << "}";
        }
        std::cout << "]";
    }
    std::cout << "]}\n";
}
