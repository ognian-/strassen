// Reachable premium thresholds. Every row reports extrema across actual
// scripts, and each max operator is taken separately over all adverse
// continuations.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
using namespace std;
using Z = long long;
constexpr Z MS = 2000000, INF = 1LL << 56, WIDE = 2000 * MS;
int fees[9][2], cap;
Z bar[10], receipt[9][2], prices[9][2][4][3];
struct Ext {
  Z mincash = INF, maxcash = -1, lo = INF, hi = -INF;
  bool possible() const { return maxcash >= 0; }
  bool operator==(const Ext &) const = default;
};
Ext combine(Ext a, Ext b, bool adversary) {
  if (!a.possible())
    return adversary ? Ext{} : b;
  if (!b.possible())
    return adversary ? Ext{} : a;
  return {adversary ? max(a.mincash, b.mincash) : min(a.mincash, b.mincash),
          max(a.maxcash, b.maxcash),
          adversary ? max(a.lo, b.lo) : min(a.lo, b.lo), max(a.hi, b.hi)};
}
struct Key {
  int a;
  Z b;
  bool operator==(const Key &) const = default;
};
struct Hash {
  size_t operator()(Key s) const { return s.a * 2246822519ULL + size_t(s.b); }
};
struct Law {
  Z lo = -INF, hi = INF;
  Ext w;
};
struct Prepared {
  Law raw;
  Z action[8][3]{};
};
unordered_map<Key, vector<Law>, Hash> memo;
unordered_map<int, Prepared> fit;
Z risk[10][601];
int residual[10][601];
vector<Z> feeset[10];
enum {
  NORMAL,
  BEFORE,
  PAID,
  LAG
}; // LAG+j commits to a particular blind action
template <bool raw> Law mul(Law a, Law b, bool adv = false) {
  if constexpr (raw) {
    if (adv)
      return {max(a.lo, b.lo), INF, combine(a.w, b.w, true)};
    if (a.lo != b.lo)
      return a.lo < b.lo ? a : b;
    return {a.lo, INF, combine(a.w, b.w, false)};
  }
  if (adv) {
    if (!a.w.possible() && !b.w.possible())
      return {min(a.lo, b.lo), max(a.hi, b.hi), {}};
    if (!a.w.possible())
      return a;
    if (!b.w.possible())
      return b;
  }
  return {max(a.lo, b.lo), min(a.hi, b.hi), combine(a.w, b.w, adv)};
}
Law add(Law a, Z cost, Z bill, Z loss) {
  if (a.w.possible()) {
    a.w.mincash += bill;
    a.w.maxcash += bill;
    a.w.lo += loss;
    a.w.hi += loss;
  }
  a.lo = a.lo > -INF ? a.lo + cost : -INF;
  a.hi = a.hi < INF ? a.hi + cost : INF;
  return a;
}
template <bool raw> Law absent(Z limit = INF) {
  return {raw ? INF : -INF, limit - 1, {}};
}
template <bool raw> Law ending(int i, Z v) {
  if (!raw && v < -bar[i])
    return absent<false>(-bar[i]);
  return {-bar[i], INF, {0, 0, -bar[i], -bar[i]}};
}
template <bool raw> Law state(int i, int r, int g, int c, Z b = 0, Z v = 0) {
  if (c < 0 || (!raw && b < 0))
    return absent<raw>();
  if (i == 9)
    return ending<raw>(i, v);
  c = residual[i][c];
  int tag = ((i * 32 + r) * 3 + g) * 601 + c;
  Prepared *order;
  Key id{tag, 0};
  if constexpr (raw) {
    auto [it, ok] = fit.try_emplace(tag);
    if (!ok)
      return it->second.raw;
    order = &it->second;
  } else {
    order = &fit.at(tag);
    if (v < order->raw.lo)
      return absent<false>(order->raw.lo);
    if (b >= c * MS + risk[i][c])
      b = WIDE;
    else if (i >= 6)
      b = *prev(upper_bound(feeset[i].begin(), feeset[i].end(), b));
    id.b = b;
    if (auto it = memo.find(id); it != memo.end()) {
      for (auto &step : it->second)
        if (step.lo <= v && v <= step.hi)
          return step;
    }
  }
  auto result = absent<raw>(), plain = result, black = result;
  bool fixed = r >= 10, lag = r >= LAG && !fixed;
  bool disabledOnly = fixed && r - 10 == i;
  for (int mask = 0; mask < 4; mask++)
    for (int pending = 0; pending <= (i != 0); pending++) {
      int due = 40 * __builtin_popcount(mask),
          payment = due + pending * fees[i][0];
      Z actual = due * MS + pending * receipt[i][0];
      if (payment > c || (!raw && actual > b))
        continue;
      Z *minima = order->action[2 * mask + pending];
      auto response = [&](int next, int forced) {
        Law all;
        for (int expire = 0; expire <= int(i > 0 && g > 0); expire++) {
          int flags = g - expire;
          auto choose = [&](int quote, int ask) {
            auto best = absent<raw>();
            for (int a = 0; a < 3; a++) {
              if (forced >= 0 && forced != a)
                continue;
              int extra = (a && !(mask & a)) ? 70 : 0;
              int d = extra + ask * fees[i][1];
              Z net = extra * MS + ask * receipt[i][1],
                amount = d * MS + prices[i][0][quote][a];
              auto tail =
                  state<raw>(i + 1, next, flags, c - payment - d,
                             b - actual - net, v - payment * MS - amount);
              auto path = add(tail, amount, net, net + prices[i][1][quote][a]);
              best = mul<raw>(best, path);
            }
            return best;
          };
          bool sight = forced == -2 && pending && !expire;
          Law branch;
          if (forced == -2) {
            branch = choose(0, !sight);
            for (int y = 1; y < 3; y++)
              branch = mul<raw>(branch, choose(y, !sight), true);
            if (!sight)
              branch = mul<raw>(branch, choose(3, 0));
          } else
            branch = choose(3, 0);
          all = expire ? mul<raw>(all, branch, true) : branch;
        }
        all = add(all, payment * MS, actual, actual);
        if (i)
          all = mul<raw>(all,
                         pending ? add(ending<raw>(i, v - payment * MS),
                                       payment * MS, actual, actual)
                                 : ending<raw>(i, v),
                         true);
        return all;
      };
      auto offer = [&](Law &current, int j, auto f) {
        if (!raw && minima[j] > v) {
          current = mul<raw>(current, absent<false>(minima[j]));
        } else {
          auto option = f();
          if constexpr (raw)
            minima[j] = option.lo;
          current = mul<raw>(current, option);
        }
      };
      if (!r || (fixed && !disabledOnly))
        offer(result, 0, [&]() { return response(r, -2); });
      else if (disabledOnly)
        offer(result, 0, [&]() { return response(NORMAL, -1); });
      else if (r == BEFORE) {
        offer(black, 0, [&]() { return response(NORMAL, -1); });
        offer(plain, 1, [&]() { return response(BEFORE, -2); });
      } else if (r == PAID) {
        offer(result, 0, [&]() {
          return mul<raw>(response(NORMAL, -1), response(PAID, -2), true);
        });
      } else
        for (int j = 0; j < 3; j++)
          offer(result, j, [&]() {
            return mul<raw>(response(NORMAL, r - LAG), response(LAG + j, -2),
                            true);
          });
    }
  if (r == BEFORE)
    result = mul<raw>(black, plain, true);
  if constexpr (raw)
    order->raw = result;
  else {
    assert(result.lo <= v && v <= result.hi);
    auto &cells = memo[id];
    for (auto &cell : cells)
      if (cell.w == result.w && cell.lo <= result.hi + 1 &&
          cell.hi >= result.lo - 1) {
        cell.lo = min(cell.lo, result.lo);
        cell.hi = max(cell.hi, result.hi);
        return cell;
      }
    cells.push_back(result);
  }
  return result;
}
template <bool raw> Law top(int r, Z b = 0, Z v = 0) {
  if (r != 6)
    return state<raw>(0, r, 2, cap, b, v);
  auto w = top<raw>(LAG, b, v);
  for (int j = 1; j < 3; j++)
    w = mul<raw>(w, top<raw>(LAG + j, b, v));
  return w;
}
void print(Ext w) {
  if (!w.possible()) {
    printf(" -1 -1 -1 -1");
    return;
  }
  printf(" %lld %lld %lld %lld", w.mincash, w.maxcash, w.lo, w.hi);
}
Z together(int r, Z lo, Z hi) {
  while (lo < hi) {
    Z mid = (lo + hi) >> 1;
    auto p = top<false>(r, 600 * MS, mid);
    if (p.w.lo <= mid)
      hi = max(lo, max(p.lo, p.w.lo));
    else
      lo = min(hi, min(p.hi + 1, p.w.lo));
  }
  return lo;
}
Z reserve(int r, Z lo) {
  Z b = cap * MS;
  if (top<false>(r, b, lo).w.possible())
    return lo;
  Z hi = lo + 500 * MS;
  while (!top<false>(r, b, hi).w.possible())
    hi += 500 * MS;
  while (lo + 1 < hi) {
    Z mid = (lo + hi) >> 1;
    auto p = top<false>(r, b, mid);
    if (p.w.possible())
      hi = max(lo + 1, p.lo);
    else
      lo = min(hi - 1, p.hi);
  }
  assert(top<false>(r, b, hi).w.possible() &&
         !top<false>(r, b, hi - 1).w.possible());
  return hi;
}
void show(int r) {
  auto s = top<true>(r);
  printf("%lld", s.lo);
  print(s.w);
  auto a = top<false>(r, WIDE, s.lo);
  print(a.w);
  auto b = a.w.maxcash > 600 * MS ? top<false>(r, 600 * MS, s.lo) : a;
  print(b.w);
  if (r < 3 || r == 6) {
    Z m = together(r, s.lo, b.w.lo);
    auto yes = top<false>(r, 600 * MS, m).w;
    auto no = top<false>(r, 600 * MS, m - 1).w;
    assert(yes.lo <= m && no.lo > m - 1);
    printf(" %lld %lld %lld %lld", m, yes.lo, no.lo, reserve(r, s.lo));
  }
  printf("\n");
}
int main() {
  assert(scanf("%d", &cap) == 1);
  for (auto &x : bar)
    assert(scanf("%lld", &x) == 1);
  for (int i = 0; i < 9; i++) {
    for (auto &x : fees[i])
      assert(scanf("%d", &x) == 1);
    for (auto &x : receipt[i])
      assert(scanf("%lld", &x) == 1);
    for (auto &table : prices[i])
      for (auto &quote : table)
        for (auto &x : quote)
          assert(scanf("%lld", &x) == 1 && x >= 0);
  }
  feeset[9] = {0};
  residual[9][0] = 0;
  for (int i = 8; i >= 0; i--) {
    bool legal[601] = {};
    for (int q = 0; q < 4; q++) {
      int d = (q & 1 ? fees[i][0] : 0) + (q & 2 ? fees[i][1] : 0);
      Z n = (q & 1 ? receipt[i][0] : 0) + (q & 2 ? receipt[i][1] : 0);
      for (int c = d; c <= cap; c++) {
        risk[i][c] = max(risk[i][c], risk[i + 1][c - d] + n - d * MS);
        if (residual[i + 1][c - d] == c - d)
          for (int e : {0, 40, 70, 80, 110})
            if (c + e <= cap)
              legal[c + e] = true;
      }
      if (i >= 6)
        for (Z x : feeset[i + 1])
          for (Z e : {0, 40, 70, 80, 110}) {
            Z v = x + n + e * MS;
            if (v <= 600 * MS)
              feeset[i].push_back(v);
          }
    }
    sort(feeset[i].begin(), feeset[i].end());
    for (int c = 1; c <= cap; c++)
      residual[i][c] = legal[c] ? c : residual[i][c - 1];
  }
  for (int r = 0; r < 7; r++)
    show(r);
  for (int r = 10; r < 19; r++)
    show(r);
  for (int r : {int(NORMAL), int(PAID), LAG + 1}) {
    auto p = state<true>(8, r, 1, cap);
    printf("%lld", p.lo);
    print(p.w);
    print(state<false>(8, r, 1, cap, WIDE, p.lo).w);
    printf("\n");
  }
}
