#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

namespace art {
constexpr int W = 480, H = 270;
struct RGB {
    uint8_t r, g, b;
    bool operator==(const RGB&) const = default;
};
static_assert(sizeof(RGB) == 3);
using Image = std::vector<RGB>;

inline RGB mix(RGB a, RGB b, double t) {
    auto lerp = [t](int x, int y) { return uint8_t(x + (y - x) * std::clamp(t,0.,1.)); };
    return {lerp(a.r,b.r),lerp(a.g,b.g),lerp(a.b,b.b)};
}
inline double noise(int x, int y) {
    uint32_t n = uint32_t(x)*374761393u + uint32_t(y)*668265263u;
    n = (n ^ (n >> 13))*1274126177u;
    return (n ^ (n >> 16))/4294967296.;
}
inline double ridge(double x, int layer) {
    double height = 0;
    for (int scale : {64,32,16,8,4,2}) {
        double p = x/scale + 13*layer;
        int i = int(std::floor(p));
        height += scale * ((1-p+i)*noise(i,scale) + (p-i)*noise(i+1,scale) - .5);
    }
    return height;
}
inline RGB landscape(int x, int y) {
    constexpr int water = 168;
    double dx = x-282, dy = y-111;
    RGB sky = y < 95 ? mix({28,20,76},{217,74,130},y/95.)
                     : mix({217,74,130},{255,164,83},(y-95)/65.);
    if (y < 88 && noise(x,y) > .997) sky = {255,217,185};
    if (dx*dx+dy*dy < 46*46 && (y < 114 || y%7 > (y-114)/12))
        sky = mix({255,253,177},{255,125,55},(dy+45)/90.);
    RGB colors[] = {{158,63,114},{92,43,102},{44,30,78}};
    if (y < water) {
        for (int i=0;i<3;i++) {
            double h = 136 + i*17 - std::abs(dx)*.18 + ridge(x,i+4)*.83;
            if (y >= h) sky = colors[i];
        }
    } else {
        double t = y-water;
        double sparkle = noise(x/7,y)*.24 + noise(x/26,y)*.12;
        sky = mix({49,32,92},{238,91,136},sparkle + .45 - t*.006);
        if (std::abs(dx+ridge(y,1)*.34) < (9+t*.53)*noise(x/20,y) && noise(x/12,y) > .26)
            sky = mix({255,206,98},{229,64,122},t/96.);
        if (std::abs(dx) > 68+t*2.4+noise(x/12,y)*34+ridge(y,4))
            sky = mix(colors[2],sky,.25);
    }
    // Foreground headlands and fir trees.
    for (int side : {x, W-1-x}) {
        int k = x < W/2 ? 21 : 12;
        int ground = int(185 + side*.52 + ridge(side,k)*.55);
        if (y >= ground) return {15,14,40};
        if (side > 150) continue;
        for (int i = side/9-2; i <= side/9+2; ++i) {
            int tx = i*9, base = int(194 + tx*.52 + ridge(tx,k)*.55);
            double height = (122-tx*.64)*(.15+.85*noise(i,k));
            double u = y-base+height;
            if (u >= 0 && y <= base && std::abs(side-tx) < .65 + u*(.08+.14*noise(i,y/3)))
                return {15,14,40};
        }
    }
    return sky;
}
inline int light(RGB c) { return (2*c.r + 3*c.g + c.b)/6; }

inline void scene(Image& out) {
    for (int y=0;y<H;++y) for (int x=0;x<W;++x) out[y*W+x]=landscape(x,y);
}
inline void edges(Image& out, const Image& in) {
    for (int i=0;i<W*H;++i) {
        int a=light(in[i]), b=light(in[i%W ? i-1:i]), c=light(in[i>=W ? i-W:i]);
        out[i]=mix({13,19,42},{90,255,229},(std::abs(a-b)+std::abs(a-c))/54.);
    }
}
inline void bright(Image& out, const Image& in) {
    for (int i=0;i<W*H;++i) out[i]=mix({},in[i],(light(in[i])-130)/65.);
}
inline void blur(Image& out, const Image& in) {
    for (int y=0;y<H;++y) for (int x=0;x<W;++x) {
        int r=0,g=0,b=0;
        for (int dy=-8;dy<=8;++dy) for (int dx=-8;dx<=8;++dx) {
            auto c=in[std::clamp(y+dy,0,H-1)*W+std::clamp(x+dx,0,W-1)];
            r+=c.r; g+=c.g; b+=c.b;
        }
        out[y*W+x]={uint8_t(r/289),uint8_t(g/289),uint8_t(b/289)};
    }
}
inline void combine(Image& out, const Image& scene, const Image& glow) {
    auto screen=[](int a,int b){ return uint8_t(255-(255-a)*(255-b)/255); };
    for (int i=0;i<W*H;++i) {
        auto a=scene[i], b=glow[i];
        out[i]={screen(a.r,b.r),screen(a.g,b.g),screen(a.b,b.b)};
    }
}
inline void film(Image& out, const Image& in) {
    for (int i=0;i<W*H;++i) {
        auto c=in[i];
        out[i]={uint8_t(std::min(255,c.r*11/10)),uint8_t(c.g*94/100),uint8_t(std::min(255,c.b+10))};
    }
}
} // namespace art
