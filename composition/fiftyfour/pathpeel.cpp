// Check weighted greedy elimination, retaining the whole obstruction on failure.
// Every neighbourhood includes the destination itself. An item can be queued
// for removal as soon as its current load fits. Neighbouring loads only decrease.
#include <bit>
#include <cstdint>

extern "C" int block(int n, const int16_t* X, const int16_t* budget,
                     const uint32_t* G, uint32_t* residual) {
    uint32_t base = 0;
    for (int j = 0; j < 32; ++j)
        if (G[j]) base |= 1U << j;
    int count = 0;
    for (int t = 0; t < n; ++t) {
        uint32_t live = base;
        const int16_t* row = X + 32*t;
        int16_t load[32] = {};
        for (uint32_t s = base; s; s &= s-1) {
            int i = std::countr_zero(s);
            if (!row[i]) {
                live ^= 1U << i;
                continue;
            }
            for (uint32_t k = G[i]; k; k &= k-1)
                load[std::countr_zero(k)] += row[i];
        }
        uint32_t remove = 0;
        for (uint32_t s = live; s; s &= s-1) {
            int i = std::countr_zero(s);
            if (load[i] <= budget[t]) remove |= 1U << i;
        }
        live ^= remove;
        while (remove && live) {
            int i = std::countr_zero(remove);
            remove &= remove-1;
            for (uint32_t k = G[i] & live; k; k &= k-1) {
                int j = std::countr_zero(k);
                if ((load[j] -= row[i]) <= budget[t]) {
                    live ^= 1U << j;
                    remove |= 1U << j;
                }
            }
        }
        residual[t] = live;
        if (live) ++count;
    }
    return count;
}
