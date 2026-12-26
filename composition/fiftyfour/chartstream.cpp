// Compile with the LIII physical generator, rank test, and packed bank prefix.
// See _chartstream.py for the import, including a count of physical link
// writes.
#include <tuple>

namespace {
struct Ledger {
  Z normalize = 0, keys = 0, flags = 0, pre = 0, post = 0, equations = 0,
    cancel = 0, checks = 0, directCalls = 0, reject = 0, negativeHits = 0,
    maxLive = 0, discards = 0, cold = 0;
};
Input mix(Input v) {
  v[0] ^= v[1];
  v[1] ^= v[2];
  v[2] ^= v[3];
  v[3] ^= v[0];
  v[0] ^= v[2];
  return v;
}
Input expand(Z key) {
  Input X{};
  X[3] = 65535;
  for (int j = 0; j < 3; ++j) {
    X[j] = (1 << j) | ((key >> (12 * j) & 4095) << 4);
    X[3] ^= X[j];
  }
  return X;
}
// No privileged generator slice. Only the graph property is used here.
Input normalize(Input v) {
  for (int j = 0; j < 4; ++j) {
    int i = j;
    while (i < 4 && !(v[i] >> j & 1))
      ++i;
    assert(i < 4);
    swap(v[j], v[i]);
    for (int k = 0; k < 4; ++k)
      if (k != j && (v[k] >> j & 1))
        v[k] ^= v[j];
  }
  assert((v[0] ^ v[1] ^ v[2] ^ v[3]) == 65535);
  return v;
}
Key<5> address(Input a) {
  Z v = 0;
  for (int i = 0; i < 3; ++i)
    v |= Z(a[i] >> 4) << (12 * i);
  Key<5> k;
  for (int i = 0; i < 5; ++i)
    k[i] = v >> (8 * i);
  return k;
}

struct Filter {
  Input X, U;
  bool ready = false;
  unsigned piv[16]{};
  Ledger &cnt;
  Input &chart() {
    if (!ready) {
      U = normalize(X);
      ++cnt.normalize;
      ready = true;
    }
    return U;
  }
  bool read(int v, bool chartMode) {
    const Input &in = chartMode ? chart() : X;
    unsigned y[4]{};
    for (int i = 0; i < 4; ++i)
      if ((v >> i) & 1)
        for (int j = 0; j < 4; ++j)
          y[j] ^= (in[j] >> (4 * i)) & 15;
    if (chartMode) {
      for (auto x : y) {
        ++cnt.checks;
        unsigned result = 0;
        for (int j = 0; j < 4; ++j)
          if (x >> j & 1)
            result ^= y[j];
        if (result != x)
          return false;
      }
    } else {
      // Common unknown C, including the first invertible contraction if
      // present.
      for (int i = 0; i < 4; ++i)
        for (int j = 0; j < 4; ++j) {
          ++cnt.equations;
          unsigned r = y[j] >> i & 1;
          for (int b = 0; b < 4; ++b)
            if (y[b] >> i & 1)
              r |= y[j] << (1 + 4 * b);
          while (r >= 2) {
            unsigned h = 30 - countl_zero(r);
            if (!piv[h]) {
              piv[h] = r;
              r = 0;
              break;
            }
            r ^= piv[h];
            ++cnt.cancel;
          }
          if (r)
            return false;
        }
    }
    return true;
  }
};

// Tags 1,2 are graph tests. The others solve the general linear system.
vector<int> choices[7];
struct Index : Bank<5> {
  template <class Complete>
  bool consult(const Key<5> &k, bool marked, Complete complete, Bill &b,
               Ledger &cnt) {
    int p, d, v = find(k.data(), p, d, b);
    if (v) {
      detach(v);
      append(v);
      bool answer = start(v)[5];
      ++b.hits;
      b.hotHits += marked;
      cnt.negativeHits += !answer;
      return answer;
    }
    bool answer = complete();
    ++b.misses;
    if (used == cap) {
      v = first;
      erase(v, b);
      ++b.evicted;
      int f = find(k.data(), p, d, b);
      assert(!f);
    } else
      v = ++used;
    memcpy(start(v), k.data(), 5);
    start(v)[5] = answer;
    set(v, 0, 0);
    set(v, 1, 0);
    set(p, d, v);
    append(v);
    return answer;
  }
};

struct Run {
  int id, lane, mode, cap, split, lead, finish, order;
  Bill b{};
  Ledger c{};
};
struct Custom {
  vector<pair<Z, bool>> words;
};
vector<Custom> extra;
void measure(Run &job) {
  auto &[id, lane, mode, cap, split, lead, finish, order, b, c] = job;
  auto &seq = choices[mode];
  assert((mode || finish) && lead <= int(seq.size()) && (!split || cap));
  bool known = mode == 1 || mode == 2;
  int len = lane < 3 ? length[lane] : int(extra[lane - 3].words.size());
  Z quota = split ? (cap + 3) / 4 : 0;
  // Header and payload are cold. Each alternating window starts again.
  vector<B> store(cap * 14);
  Index banks[2]{};
  for (int i = 0; i < len; ++i) {
    if (cap && (i == 0 || (lane >= 3 && lane <= 6 && i % 4096 == 0))) {
      if (i)
        fill(store.begin(), store.end(), 0);
      c.discards += banks[0].used + banks[1].used;
      banks[0] = Index{Bank<5>{store.data(), cap - int(quota)}};
      banks[1] = Index{Bank<5>{store.data() + 14 * (cap - quota), int(quota)}};
      ++c.cold;
    }
    Input X;
    bool truth;
    if (lane < 3)
      X = query(lane, i, truth);
    else {
      auto [u, v] = extra[lane - 3].words[i];
      X = expand(u);
      truth = v;
    }
    X = mix(X);
    // Independent control changing the physical row chart after the basis mix.
    if (order)
      for (auto &x : X)
        x ^= (x >> 4) & 15;
    ++b.queries;
    Filter f{X, {}, false, {}, c};
    bool pass = true;
    for (int j = 0; j < lead; ++j) {
      ++c.pre;
      if (!f.read(seq[j], known)) {
        pass = false;
        break;
      }
    }
    if (!pass) {
      ++c.reject;
      assert(!truth);
      continue;
    }
    auto complete = [&]() {
      if (finish) {
        ++c.directCalls;
        return direct(X);
      }
      for (int j = lead; j < int(seq.size()); ++j) {
        ++c.post;
        if (!f.read(seq[j], known))
          return false;
      }
      return true;
    };
    bool y;
    if (!cap)
      y = complete();
    else {
      auto k = address(f.chart());
      ++c.keys;
      bool mark = false;
      if (split) {
        mark = hot(X);
        ++c.flags;
      }
      y = banks[mark].consult(k, mark, complete, b, c);
      c.maxLive = max(c.maxLive, Z(banks[0].used + banks[1].used));
    }
    assert(y == truth);
    b.approvals += y;
  }
  c.discards += banks[0].used + banks[1].used;
  assert(c.keys == b.hits + b.misses && c.discards + b.evicted == b.misses);
}

} // namespace

int main() {
  int rounds, n;
  cin >> rounds;
  for (int j = 1; j <= 6; ++j) {
    cin >> n;
    for (int k = 0; k < n; ++k) {
      int a;
      cin >> a;
      choices[j].push_back(a);
    }
  }
  cin >> n;
  extra.resize(n);
  for (auto &L : extra) {
    int m;
    cin >> m;
    for (int j = 0; j < m; ++j) {
      Z k;
      int y;
      cin >> k >> y;
      L.words.emplace_back(k, y);
    }
  }
  vector<Run> jobs;
  Run j{};
  while (cin >> j.id >> j.lane >> j.mode >> j.cap >> j.split >> j.lead >>
         j.finish >> j.order)
    jobs.push_back(j);
  using Clock = chrono::steady_clock;
  for (int rep = 0; rep < rounds; ++rep) {
    if (rep == 1)
      reverse(jobs.begin(), jobs.end());
    if (rep == 2)
      rotate(jobs.begin(), jobs.begin() + jobs.size() / 3, jobs.end());
    for (auto item : jobs) {
      linkWrites = 0;
      auto t = Clock::now();
      measure(item);
      auto ns =
          chrono::duration_cast<chrono::nanoseconds>(Clock::now() - t).count();
      auto &c = item.c;
      auto &b = item.b;
      cout << rep << " " << item.id;
      for (Z z :
           {b.queries,  b.approvals,   b.hits,    b.hotHits,      b.misses,
            b.evicted,  b.tree,        b.changed, c.normalize,    c.keys,
            c.flags,    c.pre,         c.post,    c.equations,    c.cancel,
            c.checks,   c.directCalls, c.reject,  c.negativeHits, c.maxLive,
            c.discards, c.cold,        linkWrites})
        cout << " " << z;
      cout << " " << ns << '\n';
    }
  }
}
