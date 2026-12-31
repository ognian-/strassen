// Charge even a signed cancellation at the two dates where it is used.
#include "../fiftyseven/_bank.hpp"
#include <fstream>
using namespace ledger;

using Bags = vector<vector<int>>;

// Excess over the usual shortest prefix (or suffix), provided the
// specified signed mark has appeared. An arc ending the first occurrence
// seeds a multi-source shortest path calculation.
static vector<int> event(const Tape &g, const vector<int> &marks, bool rev,
                         int cap) {
  const auto &d = g.distances[rev];
  const auto &b = g.distances[!rev];
  vector<int> score(g.n, INF);
  int limit = cap - g.distances[0][g.finish];
  Bags queue(limit + 1);
  auto relax = [&](int j, int extra) {
    auto e = g.E[j];
    int x = rev ? e.b : e.a, y = rev ? e.a : e.b;
    int z = d[x] + e.w() - d[y] + extra;
    if (z < score[y] && z + d[y] + b[y] <= cap) {
      assert(z >= 0 && z <= limit);
      queue[z].push_back(y);
      score[y] = z;
    }
  };
  for (int j : marks)
    relax(j, 0);
  for (int t = 0; t <= limit; t++) {
    auto &W = queue[t];
    for (size_t j = 0; j < W.size(); j++) {
      int x = W[j];
      if (t == score[x])
        for (int i : g.edges[rev][x])
          relax(i, t);
    }
  }
  return score;
}

static int timing(Tape &g, int cap) {
  Bags fields(2 * N + 1);
  for (int j = 0; j < int(g.E.size()); ++j)
    fields[g.E[j].t + N].push_back(j);
  vector<bool> holds(g.E.size(), true);
  int erased = 0;
  for (int t = 0; t <= 2 * N; ++t) {
    if (fields[t].empty())
      continue;
    auto left = event(g, fields[2 * N - t], false, cap),
         right = event(g, fields[2 * N - t], true, cap);
    for (int j : fields[t]) {
      auto e = g.E[j];
      int slack = cap - (g.distances[0][e.a] + e.w() + g.distances[1][e.b]);
      if (min(left[e.a], right[e.b]) > slack) {
        holds[j] = false;
        ++erased;
      }
    }
  }
  if (erased) {
    vector<Arc> keep;
    for (int j = 0; j < int(g.E.size()); ++j)
      if (holds[j])
        keep.push_back(g.E[j]);
    g.E.swap(keep);
    if (!g.E.empty())
      g.shrink();
  }
  return erased;
}

static void save(const Tape &g, const string &out) {
  ofstream f(out, ios::binary);
  int h[] = {0, g.n, int(g.E.size()), g.start, g.finish};
  f.write((char *)h, sizeof h);
  f.write((char *)g.E.data(), sizeof(Arc) * g.E.size());
  assert(f.good());
}
int main(int argc, char **argv) {
  assert(argc >= 3);
  Tape g;
  g.load(argv[1]);
  g.build();
  int depth, scale;
  cin >> depth >> scale;
  assert(depth >= 50 && depth <= 65 && scale > 0 && scale <= 1000);
  // Start with the bound on unweighted length.
  unit = 1;
  if (!g.cut(2 * depth, 2 * depth, false))
    return 0;
  tariff(scale);
  int cap = 2 * depth * unit;
  // Increasing the round count is safe because every label has a
  // feasible potential. walk verifies every edge inequality.
  while (g.cut(cap, 4096)) {
    auto start = g.E.size();
    int lost = timing(g, cap);
    cout << "timing " << start << " " << lost << " " << g.E.size() << endl;
    if (g.E.empty())
      break;
    if (!lost) {
      save(g, argv[2]);
      cout << "live " << g.n << " " << g.E.size() << endl;
      return 0;
    }
  }
  cout << "excluded " << depth << endl;
}
