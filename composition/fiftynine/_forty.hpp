// Compare reachability with and without new unsettled registers.
// Each extra arc is identified by its nonempty endpoint register.
static void remaining(ledger::Tape &g, const deque<Slot> &V) {
  g.build();
  vector<int> size(631 + extra.size(), 1);
  for (int i = 631; i < int(size.size()); i++)
    cin >> size[i];
  assert(cin);
  auto tag = [&](ledger::Arc e) {
    int t = max(V[e.a].i, V[e.b].i);
    if (t <= 630 || abs(e.t) != 311)
      return e.t;
    return e.t < 0 ? -t : t;
  };
  long long nv = 0, ne = 0;
  for (auto &v : V)
    nv += size[v.i];
  for (auto e : g.E)
    ne += size[max(V[e.a].i, V[e.b].i)];
  auto bfs = [&](bool old, bool backwards) {
    int root = backwards ? g.finish : g.start;
    vector<int> Q{root}, from(g.n, -1);
    from[root] = -2;
    int amount = 0;
    for (size_t r = 0; r < Q.size(); r++) {
      for (int j : g.edges[backwards][Q[r]]) {
        auto e = g.E[j];
        int y = backwards ? e.a : e.b;
        if (old && V[y].i > 630)
          continue;
        ++amount;
        if (from[y] == -1) {
          Q.push_back(y);
          from[y] = j;
        }
      }
    }
    cout << "reach " << int(old) << " " << int(backwards) << " " << Q.size()
         << " " << amount << endl;
    return from;
  };
  cout << "expanded " << nv << " " << ne << endl;
  auto orig = bfs(true, false);
  auto back = bfs(false, true);
  auto head = bfs(false, false);
  for (int j = 0; j < g.n; j++) {
    if (V[j].i > 630 || orig[j] != -1)
      continue;
    vector<int> path{j};
    while (path.back() != g.start)
      path.push_back(g.E[head[path.back()]].a);
    reverse(path.begin(), path.end());
    cout << "trace " << j << " " << V[j].s.k << " " << V[j].i << " "
         << int(back[j] != -1) << " " << path.size() - 1;
    for (size_t r = 1; r < path.size(); r++) {
      auto e = g.E[head[path[r]]];
      cout << " " << (e.a == 0 ? 1 : V[e.a].s.k) << " " << tag(e);
    }
    if (back[j] != -1) {
      for (int y = j; y != g.finish;) {
        auto e = g.E[back[y]];
        cout << " " << (e.a == 0 ? 1 : V[e.a].s.k) << " " << tag(e);
        y = e.b;
      }
    }
    cout << endl;
  }
}
