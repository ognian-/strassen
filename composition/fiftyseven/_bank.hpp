// Exact pruning of a directed graph with integer balance labels.
// Input is a stream of triples produced in the same process environment
// by _induced.cpp. Never accept precomputed arcs for a fresh enumeration.
#pragma once
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <deque>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
namespace ledger {
using namespace std;
constexpr int N = 630, INF = 100000000;
inline int z[2 * N + 1], unit;
inline void tariff(int scale) {
  unit = scale;
  for (int i = 1; i <= N; ++i) {
    int t;
    cin >> t;
    assert(cin && abs(t) < 50000);
    z[N + i] = t;
    z[N - i] = -t;
  }
}
struct Arc {
  int a, b, t;
  int w() const { return unit - z[t + N]; }
};
struct Tape {
  int id, n, start, finish;
  vector<Arc> E;
  vector<vector<int>> edges[2];
  vector<int> distances[2];
  void load(const string &f) {
    FILE *fp = fopen(f.c_str(), "rb");
    assert(fp);
    int header[5];
    assert(fread(header, sizeof(int), 5, fp) == 5);
    id = header[0];
    n = header[1];
    start = header[3];
    finish = header[4];
    assert(n > 0 && n <= 15000000 && header[2] > 0 && header[2] <= 150000000);
    E.resize(header[2]);
    static_assert(sizeof(Arc) == 3 * sizeof(int));
    assert(fread(E.data(), sizeof(Arc), E.size(), fp) == E.size());
    assert(fgetc(fp) == EOF);
    fclose(fp);
  }
  void build() {
    for (auto &go : edges)
      go.assign(n, {});
    for (int j = 0; j < int(E.size()); ++j) {
      auto e = E[j];
      edges[0][e.a].push_back(j);
      edges[1][e.b].push_back(j);
    }
  }
  void shrink() {
    vector<int> to(n, -1);
    int count = 0;
    auto embed = [&](int a) {
      if (to[a] < 0)
        to[a] = count++;
      return to[a];
    };
    start = embed(start);
    finish = embed(finish);
    for (auto &e : E) {
      e.a = embed(e.a);
      e.b = embed(e.b);
    }
    n = count;
    build();
  }
  vector<int> walk(bool rev, int maxrounds, bool verify = true) const {
    vector<int> d(n, INF);
    int origin = rev ? finish : start;
    d[origin] = 0;
    vector<int> now{origin};
    vector<bool> seen(n);
    for (int pass = 0; !now.empty() && pass < maxrounds; ++pass) {
      vector<int> follow;
      for (int a : now) {
        for (int j : edges[rev][a]) {
          auto e = E[j];
          int b = rev ? e.a : e.b;
          if (d[b] > d[a] + e.w()) {
            d[b] = d[a] + e.w();
            assert(d[b] > -INF / 2);
            if (!seen[b]) {
              follow.push_back(b);
              seen[b] = true;
            }
          }
        }
      }
      for (int a : follow)
        seen[a] = false;
      now.swap(follow);
    }
    if (verify)
      for (auto e : E) {
        int i = rev ? e.b : e.a, k = rev ? e.a : e.b;
        assert(d[i] == INF || d[k] <= d[i] + e.w());
      }
    return d;
  }
  int distinct() const {
    set<int> seen;
    for (auto e : E)
      seen.insert(abs(e.t));
    return seen.size();
  }
  // Even when a negative cycle exists, after 128 passes every distance
  // is at most the cost of any corresponding walk of length <=128.
  // An actual sequence of at most 64 joins survives each deletion.
  bool cut(int bill, int passes, bool exact = true) {
    for (;;) {
      vector<Arc> keep;
      bool present[2 * N + 1] = {};
      for (auto e : E)
        present[N + e.t] = true;
      for (int j = 0; j < 2; ++j)
        distances[j] = walk(j, passes, exact);
      const auto &a = distances[0], &b = distances[1];
      long long floor = a[finish];
      if (exact)
        assert(floor == b[start]);
      for (auto e : E)
        if (a[e.a] != INF && b[e.b] != INF && present[N - e.t] &&
            a[e.a] + e.w() + b[e.b] <= bill)
          keep.push_back(e);
      cout << "strip " << n << " " << distinct() << " " << E.size() << " "
           << keep.size() << " " << floor << " " << b[start] << "\n";
      if (floor > bill)
        return false;
      if (keep.size() == E.size())
        return true;
      E.swap(keep);
      shrink();
    }
  }
};
} // namespace ledger
