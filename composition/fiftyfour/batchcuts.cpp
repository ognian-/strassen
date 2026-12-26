// Necessary counts through a window of one to three physical issues.
// A mark is 0..2, a possible local product 3, and an idle position 4.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>

using Row = std::array<int, 4>;
int width, n;
int marks[3], inc[8];
std::vector<int> masks;
std::vector<int> starts[8];
int counts[65536], epoch;
std::vector<int> unique;
int bits(int m) { return __builtin_popcount(m); }

void emit(int p, const Row &pattern, int x, int future,
          const std::vector<int> &pending) {
  int before = bits(x & (inc[7 - p] | future));
  // Keep writer multiplicities up to three since at most two locals leave.
  int once = 0, twice = 0, three = 0;
  for (int t : pending) {
    three |= t & twice;
    twice |= t & once;
    once |= t;
  }
  auto rec = [&](auto &call, int pos, int y, int q, int old, int now, int a,
                 int code) -> void {
    if (pos >= width || pos >= 3) {
      if (counts[code] != epoch) {
        counts[code] = epoch;
        unique.push_back(code);
      }
      return;
    }
    int j = pattern[pos];
    if (j < 3) {
      y |= marks[j];
      q |= 1 << j;
    }
    int fee = bits(y & (now | inc[7 - q]));
    call(call, pos + 1, y, q, old, now, a, 16 * code + fee);
    if (j == 3) {
      for (int i = 0; i < int(pending.size()); i++)
        if (i != a) {
          int t = pending[i];
          int z = y | t;
          int later = (once & ~(old | t)) | (twice & ~(old & t)) | three;
          int load = bits(z & (later | inc[7 - q]));
          call(call, pos + 1, z, q, t, later, i, 16 * code + load);
        }
    }
  };
  rec(rec, 0, x, p, 0, future, -1, before);
}

void solve(int p, Row pat) {
  ++epoch;
  unique.clear();
  for (int x : starts[p]) {
    std::vector<int> pending;
    int future = 0;
    for (int t : masks)
      if (t & ~x) {
        pending.push_back(t);
        future |= t;
      }
    emit(p, pat, x, future, pending);
  }
  std::sort(unique.begin(), unique.end());
  std::vector<Row> min;
  for (int m : unique) {
    Row q = {};
    for (int i = width; i >= 0; i--) {
      q[i] = m % 16;
      m /= 16;
    }
    bool good = true;
    for (const auto &t : min)
      if (t[0] <= q[0] && t[1] <= q[1] && t[2] <= q[2] && t[3] <= q[3]) {
        good = false;
        break;
      }
    if (good)
      min.push_back(q);
  }
  std::cout << p;
  for (int i = 0; i < width; i++)
    std::cout << " " << pat[i];
  for (const auto &t : min)
    for (int i = 0; i <= width; i++)
      std::cout << " " << t[i];
  std::cout << "\n";
}

int main() {
  std::cin >> width >> n;
  assert(width >= 1 && width <= 3);
  for (auto &q : marks)
    std::cin >> q;
  masks.resize(n);
  for (auto &q : masks)
    std::cin >> q;
  assert(std::cin.good());
  for (int p = 0; p < 8; p++) {
    for (int j = 0; j < 3; j++)
      if (p & (1 << j))
        inc[p] |= marks[j];
  }
  for (int p = 0; p < 8; p++) {
    std::set<int> allowed = {inc[p]};
    for (int z : masks) {
      std::vector<int> old(allowed.begin(), allowed.end());
      for (int x : old)
        allowed.insert(x | z);
    }
    starts[p].assign(allowed.begin(), allowed.end());
    for (int code = 0; code < (width == 3   ? 125
                               : width == 2 ? 25
                                            : 5);
         code++) {
      Row pat = {};
      int q = code, a = p;
      bool valid = true;
      for (int j = 0; j < width; j++) {
        int m = q % 5;
        q /= 5;
        pat[j] = m;
        if (m < 3) {
          if (a >> m & 1)
            valid = false;
          a |= 1 << m;
        }
      }
      if (valid && a != p)
        solve(p, pat);
    }
  }
}
