// Both children of a reduced box form one reusable result. Physical
// multiplicities weight every logical search counter, including leaves.
using Key = pair<pair<Point, Point>, vector<Rule>>;
map<Key, int> cache_boxes;
long long charged = 0;
bool child = false;
set<Key> translated;
set<Key> relaxed;
long long canonical_cost = 0;
void retain(const Box &z, const Stack &all) {
  set<Rule> live;
  for (auto group : all)
    for (auto a : *group) {
      ++charged;
      Z upper = a[10];
      for (int i = 0; i < 10; i++) {
        upper += a[i] * (a[i] > 0 ? z.hi[i] : z.lo[i]);
        if (z.hi[i] == z.lo[i]) {
          a[10] += a[i] * z.lo[i];
          a[i] = 0;
        }
      }
      if (upper <= 0)
        continue;
      Z g = 0;
      for (auto v : a)
        g = std::gcd(g, v);
      if (g > 1)
        for (auto &v : a)
          v /= g;
      live.insert(a);
    }
  if (child) {
    // Residual budget and widths are invariant under translations.
    Point lo{}, w{};
    set<Rule> norm;
    for (int i = 0; i < 10; i++) {
      w[i] = z.hi[i] - z.lo[i];
      lo[0] += z.lo[i];
    }
    for (auto a : live) {
      ++canonical_cost;
      for (int i = 0; i < 10; i++)
        a[10] += a[i] * z.lo[i];
      norm.insert(a);
    }
    // If even this necessary invariant is unique, no permutation can
    // save work. Otherwise those buckets require an explicit map.
    Point w2 = w;
    sort(w2.begin(), w2.end());
    vector<Rule> coarse;
    for (auto r : norm) {
      sort(r.begin(), r.begin() + 10);
      coarse.push_back(r);
    }
    sort(coarse.begin(), coarse.end());
    relaxed.emplace(make_pair(lo, w2), coarse);
    translated.emplace(make_pair(lo, w),
                       vector<Rule>(norm.begin(), norm.end()));
  }
  cache_boxes[{{z.lo, z.hi}, vector<Rule>(live.begin(), live.end())}]++;
}
void solve_boxes(long long &nodes) {
  using Entry = map<Key, int>::value_type;
  vector<const Entry *> queue;
  for (auto &e : cache_boxes)
    queue.push_back(&e);
  auto width = [](const Entry *p) {
    long long total = 0;
    for (int j = 0; j < 10; j++)
      total += p->first.first.second[j] - p->first.first.first[j];
    return total;
  };
  stable_sort(queue.begin(), queue.end(),
              [&](auto a, auto b) { return width(a) > width(b); });
  auto roots = move(cache_boxes);
  cache_boxes.clear();
  auto orig = queue.size();
  queue.resize(min<size_t>(queue.size(), 256));
  charged = 0;
  child = true;
  long long parents = queue.size(), pieces = 0, terminal = 0;
  for (auto p : queue) {
    Box b;
    b.lo = p->first.first.first;
    b.hi = p->first.first.second;
    Rules q;
    q.assign(p->first.second.begin(), p->first.second.end());
    if (!narrow(b, {&q})) {
      ++terminal;
      continue;
    }
    int w = 0, k = -1;
    for (int i = 0; i < 10; i++)
      if (b.hi[i] - b.lo[i] > w)
        k = i, w = b.hi[i] - b.lo[i];
    if (k == -1) {
      retain(b, {&q});
      ++pieces;
      continue;
    }
    Box l = b;
    l.hi[k] = l.lo[k] + w / 2;
    b.lo[k] = l.hi[k] + 1;
    for (Box z : {l, b}) {
      if (!narrow(z, {&q})) {
        ++terminal;
        continue;
      }
      ++pieces;
      retain(z, {&q});
    }
  }
  queue.clear();
  for (auto &e : cache_boxes)
    queue.push_back(&e);
  set<Point> answers;
  array<long long, 10> logical{};
  long long real = 0, reuse = 0;
#pragma omp parallel for schedule(dynamic, 8) reduction(+ : real, reuse)
  for (int k = 0; k < (int)queue.size(); k++) {
    const auto &[key, mult] = *queue[k];
    Box b;
    b.lo = key.first.first;
    b.hi = key.first.second;
    Rules reduced;
    reduced.assign(key.second.begin(), key.second.end());
    fill(work + 5, work + 10, 0);
    found.clear();
    bool done = visit(b, {&reduced});
    assert(done);
    real += work[5];
    reuse += mult - 1;
#pragma omp critical
    {
      for (int j = 5; j < 10; j++)
        logical[j] += mult * work[j];
      answers.insert(found.begin(), found.end());
    }
  }
  found = move(answers);
  nodes = logical[5];
  for (int j = 5; j < 10; j++)
    work[j] = logical[j];
  cout << -2 << " " << orig << " " << parents << " " << terminal << " "
       << pieces << " " << charged << " " << logical[5] << " " << queue.size()
       << " " << reuse << " " << real << " " << translated.size() << " "
       << canonical_cost << " " << relaxed.size() << endl;
}
