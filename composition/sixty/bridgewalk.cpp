// Normalize just the smaller release mask, under coordinate exchange and two D5 actions.
// Enumerate all second masks. Last selection is checked against the first as well.
#include <algorithm>
#include <array>
#include <cstdio>
using Board = std::array<int, 5>;
int wt[32], flips[10][32];
bool ok[32][32];

Board transpose(Board a) {
    Board b{};
    for (int i = 0; i < 5; i++)
        for (int j = 0; j < 5; j++)
            b[i] |= ((a[j] >> i) & 1) << j;
    return b;
}

bool minimal(Board b, Board t) {
    for (auto z : {b, t})
        for (int i = 0; i < 5; i++)
            for (int s : {1, 4})
                for (int g = 0; g < 10; g++) {
                    for (int j = 0; j < 5; j++) {
                        int v = flips[g][z[(i + j * s) % 5]];
                        if (v < b[j])
                            return false;
                        if (v > b[j])
                            break;
                    }
                }
    return true;
}

Board mincost(Board c) {
    Board r{};
    for (int i = 0; i < 5; i++) {
        int p = c[(i + 4) % 5] & c[(i + 1) % 5];
        r[i] = 2 - std::min({wt[c[i]], wt[p], 2});
    }
    return r;
}

bool legal(Board a, Board b) {
    for (int i = 0; i < 5; i++) {
        int j = (i + 1) % 5, k = (i + 2) % 5;
        if (!ok[a[i]][b[i]] || !ok[a[j]][b[i] & b[k]] || !ok[a[i] & a[k]][b[j]])
            return false;
    }
    return true;
}

int sum(Board a) { return a[0] + a[1] + a[2] + a[3] + a[4]; }

struct Screen {
    Board c, ct, a, mc, mt;
    int w[5][32], length[5]{};
    long long count = 0, all = 0;
    // Distance-two order makes the neighboring intersections consecutive choices.
    void extend(int i, int j, int extra) {
        if (j == 5) {
            if (!extra && ok[a[i] & a[(i + 3) % 5]][c[(i + 4) % 5]]) {
                all++;
                if (!legal(transpose(a), ct))
                    return;
                count++;
                for (int y : c)
                    std::printf("%d ", y);
                for (int y : a)
                    std::printf("%d ", y);
                std::printf("\n");
            }
            return;
        }
        for (int u = 0; u < length[i]; u++) {
            int b = w[i][u];
            if (wt[b] - mc[i] > extra)
                break;
            if (j && !ok[a[(i + 3) % 5] & b][c[(i + 4) % 5]])
                continue;
            a[i] = b;
            extend((i + 2) % 5, j + 1, extra + mc[i] - wt[b]);
        }
    }
    void check(int budget) {
        int extra = budget - sum(mc);
        int st = 0;
        for (int i = 0; i < 5; i++) {
            int m = c[(i + 1) % 5] & c[(i + 4) % 5];
            for (int k = mc[i]; k <= std::min(5, mc[i] + extra); k++)
                for (int b = 0; b < 32; b++)
                    if (wt[b] == k && ok[b][m] && ok[b][c[i]])
                        w[i][length[i]++] = b;
            if (length[i] < length[st])
                st = i;
        }
        extend(st, 0, extra);
    }
};

int main() {
    for (int i = 0; i < 32; i++)
        wt[i] = __builtin_popcount(i);
    for (int i = 0; i < 32; i++) {
        for (int j = 0; j < 32; j++)
            ok[i][j] = (wt[i] + wt[j] >= 2 && (wt[i] != 1 || wt[j] != 1 || i == j));
        for (int g = 0; g < 10; g++)
            for (int j = 0; j < 5; j++)
                if (i >> j & 1)
                    flips[g][i] |= 1 << ((g + (g >= 5 ? 4 : 1) * j) % 5);
    }
    long long pass[8]{}, total[8]{}, overall[8]{};
    for (int n = 0; n < 1 << 25; n++) {
        int k = __builtin_popcount(n);
        if (k > 7 || (n & 31) > 1)
            continue;
        Screen f;
        for (int i = 0; i < 5; i++)
            f.c[i] = (n >> (5 * i)) & 31;
        f.mc = mincost(f.c);
        if (sum(f.mc) > 15 - k)
            continue;
        f.ct = transpose(f.c);
        f.mt = mincost(f.ct);
        if (sum(f.mt) > 15 - k || !minimal(f.c, f.ct))
            continue;
        total[k]++;
        f.check(15 - k);
        pass[k] += f.count;
        overall[k] += f.all;
    }
    for (int i = 0; i < 8; i++)
        std::printf("stats %d %lld %lld %lld\n", i, total[i], overall[i], pass[i]);
}
