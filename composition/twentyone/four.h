// Four independent raw roots. Collect mandatory omissions before
// branching on optional ones, including their full dependency costs.
{
  int nopt = 0, nforced = 0, ids[4], opt[64];
  M required = 0;
  bool impossible = false;
  assert(need.size() <= 64);
  for (int i : need) {
    if (a.deps[i] == absent) {
      if (nforced == 4 || a.reps[i].two.empty()) {
        impossible = true;
        break;
      }
      ids[nforced++] = i;
    } else if (a.deps[i] && !a.reps[i].two.empty())
      opt[nopt++] = i;
    else
      required |= a.deps[i];
  }
  if (impossible || nforced + nopt < 4)
    continue;
  auto go = [&](auto &self, int j, int k, M dep) -> void {
    if (tail + __builtin_popcountll(dep) > 27 || nopt - j < 4 - k)
      return;
    if (k < 4) {
      ids[k] = opt[j];
      self(self, j + 1, k + 1, dep);
      self(self, j + 1, k, dep | a.deps[opt[j]]);
      return;
    }
    for (; j < nopt; j++)
      dep |= a.deps[opt[j]];
    auto fill = [&](auto &f, int l, M b, int both) -> void {
      if (tail + __builtin_popcountll(b) > 27)
        return;
      if (l == 4) {
        score(both, tail, b);
        return;
      }
      auto &r = a.reps[ids[l]];
      for (M d : r.two)
        f(f, l + 1, b | d, both);
      if (!both)
        for (M d : r.both)
          f(f, l + 1, b | d, 1);
    };
    fill(fill, 0, dep, 0);
  };
  go(go, 0, nforced, required);
}
