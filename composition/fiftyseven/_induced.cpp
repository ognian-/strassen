// Compare the single-term induced graphs with the graph allowing a
// change of outside address only after the previous discrepancy vanishes.
#include "_exterior.hpp"
using namespace exterior;
static bool fringe[MAXT];
static map<int, int> net[17];
static void supply() {
  for (int j = OLD + 1; j <= N; ++j)
    fringe[newvalue[j]] = true;
  for (int j = 0; j < first.n; ++j)
    if (fringe[first.v[j]])
      net[first.k][first.v[j]]++;
  for (int j = first.k; j < 16; ++j) {
    auto z = seq[j];
    net[j + 1] = net[j];
    if (fringe[z.a])
      --net[j + 1][z.a];
    if (fringe[z.b])
      net[j + 1][z.b] += (z.n == 2 ? -1 : 1);
    if (fringe[z.c])
      ++net[j + 1][z.c];
  }
}
static int outstanding(const State &s) {
  int value = 0;
  auto put = [&](int a) {
    assert(!value || value == a);
    value = a;
  };
  for (auto [a, b] : net[s.k])
    if (int(s.has(a)) != b)
      put(a);
  for (int i = 0; i < s.n + s.m; ++i) {
    int a = s.v[i];
    if (fringe[a] && (i >= s.n || !net[s.k].count(a)))
      put(a);
  }
  return value;
}
struct Core {
  Edges out, back;
  vector<int> names;
  int root, last, arcs;
  void from(Network &g, int x) {
    int n = g.positions();
    vector<int> id(n, -1);
    names = {0};
    id[0] = 0;
    for (int h = 0; h < int(names.size()); ++h) {
      int a = names[h];
      for (auto [v, t] : g.out[a]) {
        int y = newvalue[abs(t)];
        if (x > 0 && y != x && y)
          continue;
        if (id[v] < 0) {
          id[v] = int(names.size());
          names.push_back(v);
        }
      }
    }
    int z = g.ids.at(goal);
    vector<vector<int>> adj(n);
    for (int a : names)
      for (auto [v, t] : g.out[a]) {
        int y = newvalue[abs(t)];
        if (x > 0 && y != x && y)
          continue;
        adj[v].push_back(a);
      }
    int total = int(names.size());
    names = {z};
    fill(id.begin(), id.end(), -1);
    id[z] = 0;
    for (int h = 0; h < int(names.size()); ++h)
      for (int a : adj[names[h]])
        if (id[a] < 0) {
          id[a] = int(names.size());
          names.push_back(a);
        }
    root = id[0];
    last = id[z];
    assert(root > 0 && last == 0);
    out.resize(names.size());
    back.resize(names.size());
    arcs = 0;
    for (int a : names)
      for (auto [v, t] : g.out[a]) {
        int y = newvalue[abs(t)];
        if (id[v] < 0 || (x > 0 && y != x && y))
          continue;
        out[id[a]].push_back({id[v], t});
        back[id[v]].push_back({id[a], -t});
        ++arcs;
      }
    cout << "core " << x << " " << total << " " << names.size() << " " << arcs
         << " " << root << "\n";
  }
  void write(const string &name, int x) {
    FILE *f = fopen(name.c_str(), "wb");
    assert(f);
    int hdr[] = {x, int(out.size()), arcs, root, last};
    fwrite(hdr, sizeof(int), 5, f);
    for (int i = 0; i < int(out.size()); ++i)
      for (auto [v, t] : out[i]) {
        int edge[] = {i, v, t};
        fwrite(edge, sizeof(int), 3, f);
      }
    fclose(f);
  }
};
int main(int argc, char **argv) {
  read();
  supply();
  Network g;
  int selected = -1, bound = 1000000;
  if (argc > 1)
    selected = atoi(argv[1]);
  if (argc > 2)
    bound = atoi(argv[2]);
  int current = 0;
  long long forbidden = 0;
  set<int> active;
  auto filter = [&](const State &, const State &, Move, int r) {
    int x = newvalue[r];
    if (!x)
      return true;
    if (selected >= 0 && selected != x)
      return false;
    if (current && current != x) {
      ++forbidden;
      return false;
    }
    active.insert(x);
    return true;
  };
  auto record = [&](int j, const State &s, State &, Move, Tag, int) {
    static int prev = 0;
    if (prev != j) {
      current = outstanding(s);
      prev = j;
    }
  };
  bool done = g.construct(filter, record, bound);
  cout << "graph " << g.positions() << " " << g.arcs << " " << forbidden << " "
       << int(done) << " " << active.size() << endl;
  if (!done)
    return 0;
  set<int> test{selected};
  if (selected < 0 && argc > 4)
    test.insert(active.begin(), active.end());
  for (int x : test) {
    Core c;
    c.from(g, x);
    if (argc > 3)
      c.write(string(argv[3]) + "." + to_string(x), x);
    cout << flush;
  }
}
