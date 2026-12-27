// Exact six-reading supplement search on the fixed 429-column LIV instance.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <vector>
using namespace std;

namespace {
constexpr int N = 1716, D = 429, All = (1 << 14) - 1;
using Gaps = array<uint64_t, 7>;
using Set = array<uint64_t, 27>;
using Choice = array<int, 6>;
struct Orientation {
  uint64_t a, b, lo, hi;
  int fee;
  int follow(const Orientation &y) const {
    return fee + popcount((a ^ y.a) & y.lo) + popcount((b ^ y.b) & y.hi);
  }
};
using Routes = vector<Orientation>;
struct Menu {
  Routes options;
  int cheapest = 200;
};
int site[N];
Set odd_suppliers[D];
Gaps odd[N], needs[N];
int table[N][D];
Choice rows;
unsigned valid[64];
long long visits[7], binary, allocated;
int best[D + 1];
map<int, long long> totals;

// A signature run is a contiguous block in a circular speaking order.
// All cuts strictly inside a run choose a nonempty proper subset in front.
Menu placements(int selected, int limit) {
  Menu ans;
  if (!selected) {
    ans.options.push_back({0, 0, 0, 0, 0});
    ans.cheapest = 0;
    return ans;
  }
  int sig[14] = {}, blocks[64] = {}, order[12];
  int r = popcount(unsigned(selected));
  for (int i = 0; i < 6; i++)
    if (selected >> i & 1)
      for (int j = 0; j < 14; j++)
        sig[j] |= ((site[rows[i]] >> j) & 1) << i;
  int n = 0;
  for (int i = 0; i < 14; i++) {
    n += !blocks[sig[i]];
    blocks[sig[i]] |= 1 << i;
  }
  if (n != 2 * r)
    return ans;
  if (r == 1) {
    order[0] = blocks[0];
    order[1] = blocks[selected];
  } else {
    int v = sig[0], w = 0;
    for (int k = 0; k < 2 * r; k++) {
      order[k] = blocks[v];
      if (!order[k])
        return ans;
      int next = -1;
      for (int bits = selected; bits; bits &= bits - 1) {
        int u = v ^ (bits & -bits);
        if (k && u == w)
          continue;
        if (blocks[u]) {
          next = u;
          break;
        }
      }
      if (next < 0 || ((next == sig[0]) != (k == 2 * r - 1)))
        return ans;
      w = v;
      v = next;
    }
  }
  // With two bits toggling at opposite edges per address, a valid cycle
  // has exactly its immediate neighbours at Hamming distance one.
  for (int j = 0; j < r; j++) {
    int u = sig[countr_zero(unsigned(order[j]))];
    if (blocks[u ^ selected] != order[j + r])
      return ans;
    if (popcount(unsigned(order[j])) != popcount(unsigned(order[j + r])))
      return ans;
  }
  int sum = 0;
  for (int j = 0; j < 2 * r; j++)
    sum |= order[j];
  if (sum != All)
    return ans;
  // Precomputed pair indices place the j-th label's j pairs at j(j-1)/2.
  for (int flip = 0; flip < (r > 1 ? 2 : 1); flip++) {
    for (int j = 0; j < 2 * r; j++) {
      int run = order[j];
      for (int front = run; front; front = (front - 1) & run) {
        int remaining = All;
        Orientation z{};
        auto add = [&](int block) {
          remaining ^= block;
          for (unsigned u = block; u; u &= u - 1) {
            int k = countr_zero(u), start = k * (k - 1) / 2;
            uint64_t mask = (1u << k) - 1;
            uint64_t ones = remaining & mask, known = mask & ~block;
            if (start < 64) {
              z.a |= ones << start;
              z.lo |= known << start;
              if (start + k > 64) {
                z.b |= ones >> (64 - start);
                z.hi |= known >> (64 - start);
              }
            } else {
              z.b |= ones << (start - 64);
              z.hi |= known << (start - 64);
            }
          }
        };
        add(front);
        for (int k = 1; k < 2 * r; k++)
          add(order[(j + k) % (2 * r)]);
        add(run ^ front);
        z.fee = popcount(z.a) + popcount(z.b);
        if (z.fee <= limit) {
          ans.options.push_back(z);
          ans.cheapest = min(ans.cheapest, z.fee);
        }
      }
    }
    reverse(order, order + 2 * r);
  }
  return ans;
}
bool triple(int x, int y, int z) {
  int a = x & y, b = x & ~y;
  return (((a & z) == 0 && ((~x & ~y & ~z) & All) == 0) ||
          ((a & ~z) == 0 && ((~x & ~y & z) & All) == 0) ||
          ((b & z) == 0 && ((~x & y & ~z) & All) == 0) ||
          ((b & ~z) == 0 && ((~x & y & z) & All) == 0));
}
void price() {
  binary++;
  Gaps gaps = needs[rows[0]];
  for (int i = 1; i < 6; i++)
    for (int j = 0; j < 7; j++)
      gaps[j] &= needs[rows[i]][j];
  int fee = 0;
  for (int i = 0; i < 7; i++)
    for (auto c = gaps[i]; c; c &= c - 1) {
      int j = 64 * i + countr_zero(c);
      // Odd coverage is already certified. Check the remaining possible
      // common divisors of entries in this small table.
      int g = 0;
      for (int k : rows) {
        g |= table[k][j];
        if (g == 127)
          break;
      }
      if (g != 127)
        return;
      fee++;
    }
  totals[fee]++;
  unsigned parts = ~0u;
  for (int i = 0; i < 6 && parts; i++)
    for (int j = 0; j < i && parts; j++)
      for (int k = 0; k < j && parts; k++)
        if (!triple(site[rows[i]], site[rows[j]], site[rows[k]]))
          parts &= valid[(1 << i) | (1 << j) | (1 << k)];
  int cost = 200;
  for (unsigned bits = parts; bits; bits &= bits - 1) {
    int cut = countr_zero(bits);
    auto a = placements(cut, best[fee]);
    if (a.options.empty())
      continue;
    auto b = placements(63 ^ cut, best[fee]);
    if (b.options.empty())
      continue;
    if (max(a.cheapest, b.cheapest) > min(cost, best[fee]))
      continue;
    for (auto &x : a.options)
      for (auto &y : b.options)
        cost = min({cost, x.follow(y), y.follow(x)});
  }
  if (cost <= best[fee]) {
    allocated++;
    for (int i = fee; i <= D; i++)
      best[i] = min(cost, best[i]);
    cout << "winner " << fee << " " << cost;
    for (int k : rows)
      cout << " " << k;
    cout << "\n";
  }
}
// Partition by the first chosen supplier of the rarest unmet odd slot.
// At t=1 enumerate an arbitrary extra row if every slot already has a supplier.
void visit(int t, const Gaps &gaps, Set allowed) {
  visits[t]++;
  int x = 0;
  while (x < 7 && !gaps[x])
    x++;
  assert(x < 7 || t == 1);
  int j = x == 7 ? -1 : x * 64 + countr_zero(gaps[x]);
  if (t == 1) {
    for (int h = 0; h < 27; h++) {
      auto a = allowed[h];
      if (j >= 0) {
        a &= odd_suppliers[j][h];
        if (!a)
          continue;
        auto more = gaps[x] & (gaps[x] - 1);
        for (auto z = more; z && a; z &= z - 1)
          a &= odd_suppliers[x * 64 + countr_zero(z)][h];
        for (int i = x + 1; i < 7 && a; i++)
          for (auto z = gaps[i]; z && a; z &= z - 1)
            a &= odd_suppliers[i * 64 + countr_zero(z)][h];
      }
      for (; a; a &= a - 1) {
        rows[0] = h * 64 + countr_zero(a);
        price();
      }
    }
    return;
  }
  for (int h = 0; h < 27; h++)
    for (auto z = allowed[h] & odd_suppliers[j][h]; z; z &= z - 1) {
      int k = h * 64 + countr_zero(z);
      allowed[h] &= ~(1ull << (k % 64));
      rows[t - 1] = k;
      Gaps left;
      for (int i = 0; i < 7; i++)
        left[i] = gaps[i] & ~odd[k][i];
      visit(t - 1, left, allowed);
    }
}
} // namespace
int main() {
  fill(best, best + D + 1, 199);
  for (unsigned t = 0; t < 64; t++)
    for (unsigned s = 0; s < 32; s++)
      if ((s & t) != t && (s & t))
        valid[t] |= 1u << s;
  Set all{};
  Gaps goals{};
  for (int j = 0; j < D; j++)
    goals[j / 64] |= 1ull << (j % 64);
  for (int k = 0; k < N; k++) {
    all[k / 64] |= 1ull << (k % 64);
    cin >> site[k];
    assert(popcount(unsigned(site[k])) == 7);
    for (int j = 0; j < D; j++) {
      int a;
      cin >> a;
      assert(cin && a >= 0 && a <= 21);
      if (a % 2) {
        odd_suppliers[j][k / 64] |= 1ull << (k % 64);
        odd[k][j / 64] |= 1ull << (j % 64);
      }
      if (a != 1)
        needs[k][j / 64] |= 1ull << (j % 64);
      int g = 0;
      for (int u : {3, 5, 7, 11, 13, 17, 19})
        g = 2 * g + int(a % u != 0);
      table[k][j] = g;
    }
  }
  visit(6, goals, all);
  cout << "summary " << binary << " " << allocated;
  for (int t = 1; t <= 6; t++)
    cout << " " << visits[t];
  cout << "\n";
  for (auto [k, v] : totals)
    cout << "hist " << k << " " << v << "\n";
}
