// An affordable path that uses a signed label must also use its
// negative, on one side of that edge or the other.
#pragma once
#include "_bank.hpp"
namespace ledger {
static bool mates(Tape &g, int threshold) {
  const auto &F = g.distances[0], &B = g.distances[1];
  vector<vector<int>> hits(2 * N + 1);
  for (int j = 0; j < int(g.E.size()); ++j)
    hits[g.E[j].t + N].push_back(j);
  vector<bool> ok(g.E.size());
  vector<int> d(g.n, INF);
  vector<bool> queued(g.n);
  vector<int> reset;
  for (int k = 0; k <= 2 * N; ++k) {
    int anti = 2 * N - k;
    if (hits[k].empty() || hits[anti].empty())
      continue;
    for (bool rev : {false, true}) {
      const auto &src = rev ? B : F, &dst = rev ? F : B;
      deque<int> q;
      auto push = [&](int a, int c) {
        if (c >= d[a] || c + dst[a] > threshold)
          return;
        if (d[a] == INF)
          reset.push_back(a);
        d[a] = c;
        if (!queued[a]) {
          if (q.empty() || c - src[a] > d[q.front()] - src[q.front()])
            q.push_back(a);
          else
            q.push_front(a);
          queued[a] = true;
        }
      };
      for (int j : hits[k]) {
        auto e = g.E[j];
        if (rev)
          swap(e.a, e.b);
        push(e.b, src[e.a] + e.w());
      }
      while (!q.empty()) {
        int a = q.front();
        q.pop_front();
        queued[a] = false;
        for (int j : g.edges[rev][a]) {
          auto e = g.E[j];
          push(rev ? e.a : e.b, d[a] + e.w());
        }
      }
      for (int j : hits[anti]) {
        auto e = g.E[j];
        if (rev)
          swap(e.a, e.b);
        if (d[e.a] != INF && d[e.a] + e.w() + dst[e.b] <= threshold)
          ok[j] = true;
      }
      for (int a : reset)
        d[a] = INF;
      reset.clear();
    }
  }
  vector<Arc> keep;
  for (int j = 0; j < int(g.E.size()); ++j)
    if (ok[j])
      keep.push_back(g.E[j]);
  cout << "mates " << g.E.size() << " " << keep.size() << "\n" << flush;
  if (keep.size() == g.E.size())
    return true;
  g.E.swap(keep);
  g.shrink();
  return false;
}
static bool remove_unpaired(Tape &g, int threshold) {
  while (!mates(g, threshold)) {
    if (!g.cut(threshold, 512, true))
      return false;
  }
  return true;
}
} // namespace ledger
