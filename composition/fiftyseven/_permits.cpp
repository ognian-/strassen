// A demand has at most two copies of any of the oriented row types.
// For each subdemand price all possible current orders at the same time.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;
struct Edge {
  int q, letter, index;
};
static int vertices, types, targets, states, mode;
static vector<vector<Edge>> out;
static vector<int> depth, mult;
using Price = uint16_t;
static vector<vector<Price>> dist;
static vector<vector<int>> parts;
static int priceSpan;
static int state(int msk, int dup) {
  int z = 0;
  for (int i = 0; i < types; ++i)
    z += mult[i] * ((msk >> i & 1) + (dup >> i & 1));
  return z;
}
static void split(int z, int i, int p) {
  if (i == types) {
    if (p > 0 && p <= z - p)
      parts[z].push_back(p);
    return;
  }
  for (int k = 0; k <= (z / mult[i]) % 3; ++k)
    split(z, i + 1, p + k * mult[i]);
}

static void price(int z) {
  auto &v = dist[z];
  if (!v.empty())
    return;
  if (!z) {
    v.assign(vertices, 0);
    if (mode == 1)
      for (int j = 0; j < vertices; ++j)
        v[j] = depth[j];
    return;
  }
  for (int j : mult)
    if (z / j % 3)
      price(z - j);
  v.assign(vertices, priceSpan);
  if (mode == 3) {
    if (parts[z].empty())
      split(z, 0, 0);
    for (int p : parts[z]) {
      auto &a = dist[p], &b = dist[z - p];
      assert(!a.empty() && !b.empty());
      for (int j = 0; j < vertices; ++j)
        v[j] = min<int>(v[j], a[j] + b[j]);
    }
  }
  vector<vector<int>> bucket(priceSpan);
  for (int j = 0; j < vertices; ++j) {
    for (auto e : out[j])
      if (e.letter && z / e.letter % 3)
        v[j] = min<int>(v[j], 1 + dist[z - e.letter][e.q]);
    if (v[j] < priceSpan)
      bucket[v[j]].push_back(j);
  }
  // Ignoring a reading, every edge reverses. A free reset adds
  // reverse edges of length zero from home to all other vertices.
  for (int k = 0; k < priceSpan; ++k) {
    auto &q = bucket[k];
    while (!q.empty()) {
      int u = q.back();
      q.pop_back();
      if (v[u] != k)
        continue;
      if (!u && mode == 2)
        for (int j = 1; j < vertices; ++j)
          if (k < v[j]) {
            v[j] = k;
            q.push_back(j);
          }
      for (auto e : out[u])
        if (k + 1 < v[e.q]) {
          v[e.q] = k + 1;
          bucket[k + 1].push_back(e.q);
        }
    }
  }
  assert(*max_element(v.begin(), v.end()) < priceSpan);
}

static vector<int> script;
static void extract(int p, int z) {
  int remaining = dist[z][p];
  if (!remaining) {
    assert(!z && (mode != 1 || p == 0));
    return;
  }
  if (mode == 2 && p && dist[z][0] == remaining) {
    script.push_back(-1);
    extract(0, z);
    return;
  }
  if (mode == 3)
    for (int a : parts[z]) {
      if (remaining == dist[a][p] + dist[z - a][p]) {
        script.push_back(-2);
        extract(p, a);
        script.push_back(-3);
        extract(p, z - a);
        return;
      }
    }
  for (auto e : out[p]) {
    int use = z - (e.letter && z / e.letter % 3 ? e.letter : 0);
    if (remaining == dist[use][e.q] + 1) {
      script.push_back(e.index);
      extract(e.q, use);
      return;
    }
  }
  assert(false);
}

static int diff(int target, int current) {
  int t = 0;
  for (int a : mult)
    t += max(0, (target / a) % 3 - (current / a) % 3) * a;
  return t;
}

struct Demand {
  int z, goal, pay;
};
static vector<Demand> tasks;
static bool chosen(const Demand &v, int problem) {
  return v.goal >> problem & 1;
}
using Word = vector<int>;
static void show(const Word &w) {
  for (int i : w)
    printf(" %d", i);
  puts("");
}
static void compare() {
  // Three clients: rational, integral, and integral after one erasure.
  // Previously purchased readings can be used again for free.
  array<int, 3> base;
  for (int i = 0; i < 3; ++i) {
    base[i] = priceSpan;
    for (auto v : tasks)
      if (chosen(v, i))
        base[i] = min<int>(base[i], dist[v.z][0]);
  }
  int horizon = *min_element(base.begin(), base.end());
  map<pair<int, int>, Word> queue;
  queue[make_pair(0, 0)] = {};
  bool conflict = false;
  for (int k = 0; k <= horizon; ++k) {
    map<pair<int, int>, Word> next;
    map<int, pair<int, int>> full;
    int optimal = priceSpan;
    pair<int, int> pick;
    array<int, 3> suffix{};
    for (const auto &[data, w] : queue) {
      auto [p, u] = data;
      int value = 0;
      array<int, 3> last{};
      for (int i = 0; i < 3; ++i) {
        int fee = priceSpan;
        for (auto v : tasks)
          if (chosen(v, i)) {
            int a = diff(v.z, u);
            if (dist[a][p] < fee) {
              fee = dist[a][p];
              last[i] = a;
            }
          }
        assert(fee + k >= base[i]);
        value = max(value, k + fee - base[i]);
      }
      if (value < optimal) {
        optimal = value;
        pick = data;
        suffix = last;
      }
      if (!conflict && last[1] == 0 && mode == 0) {
        int cost = dist[last[2]][p];
        auto it = full.emplace(p, make_pair(u, cost));
        if (!it.second && it.first->second.second != cost) {
          auto [v, e] = it.first->second;
          printf("collision %d %d %d %d %d", k, p, e, cost, v);
          show(queue.at({p, v}));
          printf("other %d", u);
          show(w);
          conflict = true;
        }
      }
      if (k == horizon)
        continue;
      for (auto e : out[p]) {
        int v = u + (e.letter && u / e.letter % 3 < 2 ? e.letter : 0);
        if (next.count({e.q, v}))
          continue;
        Word path = w;
        path.push_back(e.index);
        next[{e.q, v}] = move(path);
      }
    }
    printf("common %d %d %zu %d", mode, k, queue.size(), optimal);
    show(queue.at(pick));
    for (int j = 0; j < 3; ++j) {
      script.clear();
      extract(pick.first, suffix[j]);
      printf("suffix %d %d", j, base[j]);
      show(script);
    }
    queue.swap(next);
  }
}

int main() {
  int cap;
  assert(scanf("%d%d%d%d", &vertices, &types, &targets, &cap) == 4);
  assert(types <= 10);
  states = 1;
  for (int i = 0; i < types; ++i) {
    mult.push_back(states);
    states *= 3;
  }
  priceSpan = (2 * types + 2) * (2 * cap + 1);
  out.resize(vertices);
  depth.resize(vertices);
  parts.resize(states);
  for (int i = 0; i < vertices; ++i) {
    int len;
    assert(scanf("%d%d", &depth[i], &len) == 2);
    for (int j = 0; j < len; ++j) {
      int q, letter, edge;
      assert(scanf("%d%d%d", &q, &letter, &edge) == 3);
      out[i].push_back({q, letter < 0 ? 0 : mult[letter], edge});
    }
  }
  for (int i = 0; i < targets; ++i) {
    int a, b, flags, pay;
    assert(scanf("%d%d%d%d", &a, &b, &flags, &pay) == 4);
    tasks.push_back({state(a, b), flags, pay});
  }
  for (mode = 0; mode < 4; ++mode) {
    dist.clear();
    dist.resize(states);
    for (auto v : tasks)
      price(v.z);
    int touched = 0;
    for (auto &v : dist)
      touched += !v.empty();
    printf("mode %d %d\n", mode, touched);
    for (int j = 0; j < targets; ++j) {
      int z = tasks[j].z;
      script.clear();
      extract(0, z);
      printf("demand %d %d", j, dist[z][0]);
      show(script);
    }
    if (mode <= 1)
      compare();
    fflush(stdout);
  }
}
