// Slowly advect reflections with two counter-propagating wave fields.
#include <cmath>
#include <algorithm>
#include <cstdint>
extern "C" void water(uint8_t *dst, const uint8_t *src, float t) {
    constexpr int w=1920, h=267;
    float a[2048],b[2048],c[2048],d[2048];
    for(int i=0;i<2048;i++){
        float phase=i*.00306796158f;
        a[i]=sinf(phase*5+t*.86f)*1.2f+cosf(phase*13-t*.75f)*1.03f+sinf(phase*37+t*1.31f)*.46f;
        b[i]=sinf(phase*8-t*.72f)+.52f*cosf(phase*21+t*1.42f);
        c[i]=sinf(phase*7+t*.54f)*.38f+cosf(phase*33-t*1.28f)*.46f;
        d[i]=cosf(phase*11-t*.85f)*.68f+sinf(phase*23+t*1.18f)*.19f;
    }
    for(int y=0;y<h;y++){
        float j=y/267.f;
        float s=(.92f+j*1.32f)*std::min(y*.0625f,1.f);
        float ph=y*1.32f+std::sin(y*43.f)*.57f;
        float r=2.5f*sinf(ph+t*1.11f)+1.8f*sinf(ph*.83f-t*1.5f);
        int k=std::round(95.f*std::sin(ph*.38f-t*.27f)+y*41.f),l=y*21+std::round(28.f*cosf(ph*.15f+t*.21f));
        for(int x=0;x<w;x++){
            float u=std::clamp(x+s*(a[(x+k)&2047]+b[(x-l)&2047]+r),.0f,w-1.01f);
            float v=std::clamp(y+s*.48f*(c[(x+l)&2047]+d[(x-k)&2047]),.0f,h-1.01f);
            int it=((int)v*w+(int)u)*3;
            float dx=u-(int)u,dy=v-(int)v;
            for(int ch=0;ch<3;ch++){
                const auto *p=src+it+ch;
                float f=p[0]+dx*(p[3]-p[0]),g=p[3*w]+dx*(p[3*w+3]-p[3*w]);
                *dst++=uint8_t(f+(g-f)*dy+.5f);
            }
        }
    }
}
