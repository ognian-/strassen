// Strict histories with up to four auxiliary joins, before checking the
// plan-specific guards. Distinguish auxiliary from original instructions.
// Outstanding debts of identical signed value are interchangeable.
#include "loans.hpp"
using namespace loans;
namespace {
Move hist[8];
int date[8];
long cnt[5][3] = {};
long entered[9], kept[9];
void visit(const State &s, int step) {
  entered[step]++;
#ifndef UNFILTERED
  if (!possible(s, (8 - step - s.m) / 2))
    return;
#endif
  kept[step]++;
  if (s.k == 16 && s.m == 0) {
    using P = pair<int, int>;
    map<P, int> delta;
    map<int, int> net;
    for (int a = 0; a < step; a++) {
      Move z = hist[a];
      if (z.n == 2)
        delta[minmax(z.a, z.b)]++;
      else
        delta[minmax(z.b, z.c)]--;
    }
    bool bad = false;
    for (auto [p, v] : delta)
      if (v) {
        bad = true;
        net[p.first] += v;
        net[p.second] += v;
      }
    int tag = bad ? 1 + any_of(net.begin(), net.end(),
                               [](auto p) { return p.second != 0; })
                  : 0;
    cnt[step / 2][tag]++;
    if (bad) {
      cout << "path " << step << " " << tag << "\n";
      for (int j = 0; j < step; j++)
        write(date[j], hist[j]);
    }
    return;
  }
  if (step >= 8)
    return;
  date[step] = s.k;
  s.branches(step + s.m < 8, [&](State &t, Move z) {
    t.step();
    hist[step] = z;
    visit(t, step + 1);
  });
}
} // namespace
int main() {
  setup();
  initD();
  hist[0] = loan;
  date[0] = start;
  visit(first, 1);
  for (int r = 1; r <= 4; r++)
    cout << "orders " << r << " " << cnt[r][0] << " " << cnt[r][1] << " "
         << cnt[r][2] << "\n";
  for (int d = 1; d <= 8; d++)
    cout << "visits " << d << " " << entered[d] << " " << kept[d] << "\n";
}
