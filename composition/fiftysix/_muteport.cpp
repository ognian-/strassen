// Use the original exhaustive introducing search. On bit 10 the common
// coordinate has been removed. The other two give four distinct codes.
#define main archived_main
#include "../fiftyfour/rightgaps.cpp"
#undef main

int main() {
    support.resize(84);
    for (Mask& t : support) {
        std::cin >> t;
        assert(t < (Mask(1)<<36));
        assert(!(((t>>12)|(t>>24)) & ~t & 4095));
        t &= ~Mask(1024);
    }
    assert(std::cin);
    for (int i=0;i<4096;++i) {
        int x=0;
        for (int j=0;j<4;++j)
            x=5*x+((i>>j)&1)+((i>>(j+4))&1)+2*((i>>(j+8))&1);
        digit[i]=x;
    }
    height=15;
    bool ok=search(0);
    assert(!ok);
    std::cout << visited << "\n";
}
