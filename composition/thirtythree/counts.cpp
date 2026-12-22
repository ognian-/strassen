// Each physical state has a set of acceptable terminal labels.
// Equal sets may be collapsed only AFTER computing all three replies.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <tuple>
#include <vector>

using namespace std;
using Row = array<unsigned long long, 3>;
struct Costs {
  unsigned block[24][256]{};
  vector<unsigned> hits;
  vector<unsigned char> memo;
  int chunks;
  Costs(const vector<int> &labels, int m) : hits(m) {
    map<int, int> ids;
    assert(labels.size() <= 192);
    chunks = (labels.size() + 7) / 8;
    for (int j = 0; j < (int)labels.size(); j++) {
      assert(labels[j]);
      int k = ids.emplace(labels[j], ids.size()).first->second;
      assert(k < 21);
      for (int a = 0; a < 256; a++)
        if (a >> (j % 8) & 1)
          block[j / 8][a] |= 1u << k;
      for (int h = 0; h < m; h++)
        if (labels[j] >> h & 1)
          hits[h] |= 1u << k;
    }
    memo.resize(1u << ids.size(), 255);
    memo[0] = 0;
  }
  int need(unsigned s) {
    auto &b = memo[s];
    if (b == 255)
      for (auto h : hits)
        if ((s & -s) & h)
          b = min<int>(b, 1 + need(s & ~h));
    return b;
  }
  unsigned code(const Row &r) {
    unsigned key = 0;
    for (int i = 0; i < chunks; i++)
      key |= block[i][(r[i / 8] >> (8 * (i % 8))) & 255];
    return key;
  }
};
#ifdef DISAGREE
constexpr int slot=0;
#else
constexpr int slot=1;
#endif
int main() {
  int n, m, limit, queries;
  while (cin >> n >> m >> limit >> queries) {
    vector<int> x(n), goals(n), order;
    for (auto &v : x)
      cin >> v;
    for (auto &v : goals)
      cin >> v;
    Costs costs(goals, m);
    vector<vector<Row>> p(limit);
    for (int q = 1; q < limit; q++) {
      order.push_back(q);
      p[q].resize(1 + popcount(unsigned(q)));
      for (int i = 0; i < n; i++)
        p[q][popcount(unsigned(x[i] & q))][i / 64] |= 1ull << (i % 64);
    }
    stable_sort(order.begin(), order.end(), [](unsigned a, unsigned b) {
      return popcount(a) < popcount(b);
    });
    while (queries--) {
      int probe, reply, upper;
      cin >> probe >> reply >> upper;
      auto h = p[probe][reply];
      auto price = [&](Row g, int cap, int budget) {
        Row a, b;
        for (int i = 0; i < 3; i++) {
          a[i] = h[i] & g[i];
          b[i] = h[i] ^ g[i];
        }
        unsigned sure = costs.code(a);
        if (costs.need(sure) > cap)
          return -1;
        if (costs.need(sure | costs.code(b)) <= cap)
          return 0;
#ifdef DISAGREE
        if (sure) return -1;
#endif
        for (int z : order) {
          if (popcount(unsigned(z)) > budget)
            break;
          bool ok = true;
          for (auto f : p[z]) {
            for (int i = 0; i < 3; i++)
              f[i] &= b[i];
            if (costs.need(sure | costs.code(f)) > cap) {
              ok = false;
              break;
            }
          }
          if (ok)
            return z;
        }
        return -1;
      };
      int best = 100, second = -1, cap = upper;
      vector<int> plan;
#ifdef PARETO
      Row everyone{};
      for(int i=0;i<n;++i)everyone[i/64]|=1ull<<(i%64);
      cap=costs.need(costs.code(everyone));
      cout << cap << " " << 0 << " " << 0 << " ";
#endif
      for (; cap > 0; cap--) {
        int paid = 1000000, win = -1;
        vector<int> temp;
        for (int u : order) {
          int bits = popcount(unsigned(u));
          int budget = paid - bits - (u > win);
#ifdef EXPECT
          budget=1000;
#endif
          if (budget < 0)
            continue;
          vector<int> moves;
          int worst = 0;
#ifdef EXPECT
          int expected=0;
#ifdef ENVELOPE
          int clean=0;
#endif
#endif
          for (auto g : p[u]) {
            int z = price(g, cap, budget);
            if (z < 0)
              break;
            worst = max(worst, popcount(unsigned(z)));
#ifdef EXPECT
#ifdef ENVELOPE
            for(int i=0;i<3;i++)clean+=popcount(g[i]&h[i])*max(slot,popcount(unsigned(z)));
#endif
#ifdef MIXTURE
            for (int i = 0; i < 3; i++)
              expected += (popcount(g[i]) + popcount(g[i] & h[i])) *
                          max(slot, popcount(unsigned(z)));
#else
            for (int i = 0; i < 3; i++)
              expected += popcount(g[i] & h[i]) * popcount(unsigned(z));
#endif
#endif
            moves.push_back(z);
          }
          if (moves.size() != p[u].size())
            continue;
#ifdef EXPECT
          for(int i=0;i<3;i++)expected+=bits*popcount(h[i]);
#ifdef MIXTURE
          expected += bits * n;
#endif
#ifdef ENVELOPE
          for(int i=0;i<3;i++)clean+=bits*popcount(h[i]);
          cout<<cap<<" "<<clean<<" "<<expected-2*clean<<" "<<u<<" ";
          for(int q:moves)cout<<q<<" ";
#endif
          if (expected>=paid)continue;
          paid=expected;
#else
          paid = bits + worst;
#endif
          win = u;
          temp = moves;
        }
        if (win < 0)
          break;
#if defined(PARETO) && !defined(ENVELOPE)
        {
          cout << cap << " " << paid << " " << win << " ";
          for(int q:temp)cout<<q<<" ";
        }
#endif
        best = paid;
        second = win;
        plan = temp;
      }
#ifdef PARETO
      cout<<endl;
      continue;
#endif
      assert(second > 0);
      cout << cap + 1 << " " << best << " " << second;
      for (auto z : plan)
        cout << " " << z;
      cout << endl;
    }
  }
}
