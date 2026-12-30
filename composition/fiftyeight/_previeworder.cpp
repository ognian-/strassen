// Pay each table in its own mode, then use one common order.
// Keep LVII's first-hit billing, subset DP and tie rule unchanged.
#define main previous_driver
#include "../fiftyseven/_jointorders.cpp"
#undef main

void solve_menu() {
    candidates.clear();
    allow.clear();
    auto first = solve(0, 1).first;
    auto last = solve(1024, 1).first;
    assert(last.slope == 0);
    divide(first, last);
    printf("%zu\n", candidates.size());
    for (auto& [b,w] : candidates) {
        printf("%d %d", b.second, -b.first);
        for (int j : w) printf(" %d",j);
        puts("");
    }
}
int main() {
    int t = readint();
    while (t--) {
        input();
        assert(free_mode == 0);
        solve_menu();
        int n = m, count = vol;
        auto tables = std::move(endpoints);
        input();
        assert(free_mode == 1 && n == m);
        solve_menu();
        vol += count;
        for (size_t j=0; j<tables.size(); j++)
            endpoints[j].insert(endpoints[j].end(),tables[j].begin(),tables[j].end());
        solve_menu();
    }
    return 0;
}
