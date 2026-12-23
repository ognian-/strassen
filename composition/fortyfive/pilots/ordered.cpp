// Quotient lower bounds on the sum of live excesses. No states are
// discarded by a backwards viability pass. The layer index is implicit.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using mask = __uint128_t;
using word = uint64_t;
inline int low(mask v) {
  return word(v) ? countr_zero(word(v)) : 64 + countr_zero(word(v >> 64));
}
inline int pop(mask v) { return popcount(word(v)) + popcount(word(v >> 64)); }
inline mask bit(int i) { return mask{1} << i; }
#ifdef THIRD
constexpr int K = 8;
#else
constexpr int K = 6;
#endif
using Cost = array<int, 3>;
struct State {
  mask live;
  array<Cost, K> dist;
  State(mask L = 0) : live(L) { dist.fill({10000, 10000, 10000}); }
};
inline void update(Cost &c, const Cost &v, int n) {
  c[2] = min(c[2], v[2] + max(0, n - 14) + max(0, n - 15));
  for (int i = 0; i < 2; i++)
    c[i] = min(c[i], v[i] + max(0, n - 14 - i));
}
int main() {
  int row, outs;
#ifdef FLAGS
  int flag;
#endif
  array<array<int, 67>, 3> permutation{};
  for (auto &p : permutation)
    for (int j = 1; j <= 66; j++)
      cin >> p[j];
#ifdef FLAGS
  while (cin >> row >> flag >> outs) {
#else
  while (cin >> row >> outs) {
#endif
    mask args[67] = {}, use[67] = {}, full = 0, live = 0;
    for (int i = 19; i <= 66; i++) {
      int a, b;
      cin >> a >> b;
      args[i] = bit(a) | bit(b);
      use[a] |= bit(i);
      use[b] |= bit(i);
      full |= bit(i);
    }
    for (int i = 0, a; i < outs; i++) {
      cin >> a;
      use[a] |= 1;
    }
    for (int i = 1; i <= 18; i++)
      if (use[i])
        live |= bit(i);
    assert(pop(live) == 15);
    unordered_map<word, State> cur, nxt;
    cur[word(full >> 19)] = State(live);
    cur.begin()->second.dist.fill({1, 0, 1});
    int states = 1, arcs = 0;
    array<int, K - 1> groups;
    groups.fill(1);
    for (int depth = 0; depth < 48; depth++) {
      nxt.clear();
      for (const auto &[r, s] : cur) {
        mask m = mask(r) << 19;
        for (mask todo = m; todo; todo &= todo - 1) {
          int i = low(todo);
          if (args[i] & m)
            continue;
          mask q = m ^ bit(i), L = s.live | bit(i);
          for (mask v = args[i]; v; v &= v - 1) {
            int j = low(v);
            if (!(use[j] & (q | 1)))
              L &= ~bit(j);
          }
          int n = pop(L);
          if (n > 17)
            continue;
          arcs++;
          auto &u = nxt.try_emplace(word(q >> 19), L).first->second;
          assert(u.live == L);
          for (int k = 0; k < K; k++)
            update(u.dist[k], s.dist[k], n);
        }
      }
      cur.swap(nxt);
      states += cur.size();
      // keys: unordered counts, ordered capped word, three fixed renamings,
      // then no merging. The rank order is by physical identifier or
      // permutation.
      array<unordered_map<word, Cost>, K - 1> best;
      vector<array<word, K - 1>> keys;
      vector<State *> stored;
      for (auto &[r, s] : cur) {
        mask m = (mask(r) << 19) | 1;
        array<word, K - 1> z{};
        array<array<int, 17>, 3> letters{};
        int j = 0;
        for (mask v = s.live; v; v &= v - 1) {
          int x = low(v);
          int y = min(3, pop(use[x] & m));
          assert(y > 0);
          z[0] += word(1) << (5 * (y - 1));
          z[1] = 4 * z[1] + y;
          for (int k = 0; k < 3; k++)
            letters[k][j] = 4 * permutation[k][x] + y;
          j++;
        }
        for (int k = 0; k < 3; k++) {
          sort(letters[k].begin(), letters[k].begin() + j);
          for (int t = 0; t < j; t++)
            z[k + 2] = 4 * z[k + 2] + (letters[k][t] & 3);
        }
#ifdef THIRD
        // A capped word has at most 34 bits. The largest extra
        // reading has 18 bits and therefore remains injectively packed.
        word mark = word(m >> 51) & 65535;
#ifdef RELEASE_SUM
        mark = 0;
        for (mask v = s.live; v; v &= v - 1) {
          int x = low(v);
          if (pop(use[x] & m) == 1)
            mark += x;
        }
        mark %= RELEASE_SUM;
#ifdef RELEASE_FLAG
        mark += RELEASE_SUM * (word(m >> RELEASE_FLAG) & 1);
#endif
#endif
#ifdef FLAGS
        if (flag <= 66)
          mark = word(m >> flag) & 1;
        else if (flag == 67)
          mark = word(m >> 21) & 4097;
        else if (flag == 68)
          mark |= (word(m >> 21) & 1) << 16 | (word(m >> 33) & 1) << 17;
        else
          mark = word(s.live >> (flag - 68)) & 1;
#endif
        for (int k = 3; k <= 4; k++)
          z[k + 2] = (z[k] << 18) | mark;
#endif
        for (int k = 0; k < K - 1; k++) {
          auto &c = best[k].try_emplace(z[k], s.dist[k]).first->second;
          update(c, s.dist[k], 0);
        }
        keys.push_back(z);
        stored.push_back(&s);
      }
      for (int k = 0; k < K - 1; k++) {
        groups[k] += best[k].size();
        for (size_t j = 0; j < stored.size(); j++)
          stored[j]->dist[k] = best[k].at(keys[j][k]);
      }
    }
    if (cur.empty()) {
      cout << row << " " << states << " " << arcs << endl;
      continue;
    }
    assert(cur.size() == 1 && cur.contains(0));
    cout << row << " " << states << " " << arcs;
    for (int k = 0; k < K; k++) {
      auto p = cur.at(0).dist[k];
      cout << " " << (k == K - 1 ? states : groups[k]) << " " << p[0] << " "
           << p[1];
#ifdef THIRD
      cout << " " << p[2];
#endif
    }
    cout << endl;
  }
}
