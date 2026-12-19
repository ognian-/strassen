#define FIVE_DIGITS
#include "../nineteen/digits.cpp"

int main() {
  int N;
  unsigned f;
  cin >> N >> f;
  vector<Type> groups(N);
  for (auto &g : groups) {
    int n;
    cin >> g.count >> g.first >> n;
    assert(n <= 32);
    g.rows.resize(n);
    for (auto &v : g.rows)
      for (int j = 0; j < 21; j++) {
        int x;
        cin >> x;
        v[j] = x;
      }
  }
  vector<string> d(N);
  for (auto &row : d)
    cin >> row;

  struct Stats {
    Wide total[5][5] = {};
    long long cases = 0, solved = 0, minimal = 0;
    array<int, 5> sample[5][5] = {};
  };
  vector<Stats> results(N);
  vector<unsigned char> table(N * N * N);
  vector<vector<unsigned>> binary(N);
  for (int i = 0; i < N; i++)
    for (auto v : groups[i].rows) {
      unsigned x = 0;
      for (int j = 0; j < 21; j++)
        x |= (v[j] & 1u) << j;
      if (x)
        binary[i].push_back(x);
    }
  auto idx = [N](int i, int j, int k) { return (i * N + j) * N + k; };
  auto triple = [&](int i) {
    for (int j = 0; j < i; j++)
      for (int k = 0; k < j; k++) {
        int t = min({d[i][j], d[i][k], d[j][k]}) - '0';
        int v =
            t == 1 ? 1
                   : arrival(groups[i].rows, groups[j].rows, groups[k].rows, f);

        table[idx(i, j, k)] = v;
      }
  };
  // Colexicographic addressing for unordered subsets. Each descending
  // triple indexes a bitset of fourth elements surviving the first lift.
  auto c2 = [](int i) { return i * (i - 1) / 2; };
  auto c3 = [&](int i) { return c2(i) * (i - 2) / 3; };
  auto c4 = [&](int i) { return int(1LL * c3(i) * (i - 3) / 4); };
  vector<unsigned char> lift(c4(N));
  int words = (N + 63) / 64;
  vector<uint64_t> viable(size_t(c3(N)) * words);
  auto mask = [&](int i, int j, int k) {
    return viable.data() + (c3(i) + c2(j) + k) * words;
  };
  auto value = [&](int i, int j, int k) {
    return lift.data() + c4(i) + c3(j) + c2(k);
  };
  auto four = [&](int i) {
    Stats &s = results[i];
    for (int j = 0; j < i; j++)
      for (int k = 0; k < j; k++) {
        int best = table[idx(i, j, k)];
        unsigned piv[21] = {};
        auto insert = [](unsigned *p, unsigned v) {
          while (v) {
            int b = __builtin_ctz(v);
            if (!p[b]) {
              p[b] = v;
              break;
            }
            v ^= p[b];
          }
        };
        if (best > 1)
          for (int h : {i, j, k})
            for (unsigned x : binary[h])
              insert(piv, x);
        for (int l = 0; l < k; l++) {
          int t = min({best, int(table[idx(i, j, l)]), int(table[idx(i, k, l)]),
                       int(table[idx(j, k, l)])});
          int r = t;
          if (t == 2) {
            unsigned p[21];
            copy(piv, piv + 21, p);
            for (unsigned x : binary[l])
              insert(p, x);
            unsigned v = f;
            while (v && p[__builtin_ctz(v)])
              v ^= p[__builtin_ctz(v)];
            if (!v)
              r = 1;
          } else if (t > 2) {
            s.solved++;
            r = arrival(groups[i].rows, groups[j].rows, groups[k].rows, f,
                        groups[l].rows);
          }
          assert(r <= t);
          value(i, j, k)[l] = r;
          if (r > 1)
            mask(i, j, k)[l / 64] |= 1ULL << (l % 64);
          s.minimal += r < t;
        }
      }
  };
#ifdef MEASURE_DIGITS
  // The ith worker bucket belongs exclusively to sets with largest index i.
  using Pair = array<Wide, 2>;
  vector<vector<Pair>> mass(N, vector<Pair>(N)), firstHit = mass;
  vector<int> priority;
#endif
  auto five = [&](int i) {
    auto &s = results[i];
    for (int j = 3; j < i; j++)
      for (int k = 2; k < j; k++) {
        auto head = mask(i, j, k);
        for (int l = 1; l < k; l++) {
          int r = value(i, j, k)[l];
          if (r == 1)
            continue;
          auto a = mask(i, j, l), b = mask(i, k, l), c = mask(j, k, l);
          unsigned piv[21] = {};
          auto insert = [](unsigned *p, unsigned v) {
            while (v) {
              int t = __builtin_ctz(v);
              if (!p[t]) {
                p[t] = v;
                break;
              }
              v ^= p[t];
            }
          };
          bool ready = false;
          for (int w = 0; w * 64 < l; w++) {
            uint64_t bits = head[w] & a[w] & b[w] & c[w];
            while (bits) {
              int m = w * 64 + __builtin_ctzll(bits);
              bits &= bits - 1;
              int t = min({r, int(value(i, j, k)[m]), int(value(i, j, l)[m]),
                           int(value(i, k, l)[m]), int(value(j, k, l)[m])});
              assert(t > 1 && m < l);
              int next = t;
              if (t == 2) {
                if (!ready) {
                  for (int h : {i, j, k, l})
                    for (auto v : binary[h])
                      insert(piv, v);
                  ready = true;
                }
                unsigned p[21];
                copy(piv, piv + 21, p);
                for (auto v : binary[m])
                  insert(p, v);
                unsigned x = f;
                while (x && p[__builtin_ctz(x)])
                  x ^= p[__builtin_ctz(x)];
                next = x ? 2 : 1;
              } else {
                s.solved++;
                next = arrival(groups[i].rows, groups[j].rows, groups[k].rows,
                               f, groups[l].rows, groups[m].rows);
              }
              assert(next <= t);
#ifdef MEASURE_DIGITS
              if (next < t) {
                Wide q = Wide(groups[i].count) * groups[j].count *
                         groups[k].count * groups[l].count * groups[m].count;
                auto add = [&](Pair &a) {
                  ++a[0];
                  a[1] += q;
                };
                if (priority.empty()) {
                  for (int x : {i, j, k, l, m})
                    add(mass[i][x]);
                } else
                  add(firstHit[i][min({priority[i], priority[j], priority[k],
                                       priority[l], priority[m]})]);
              }
#endif
              if (next < t && !s.total[t][next])
                s.sample[t][next] = {groups[m].first, groups[l].first,
                                     groups[k].first, groups[j].first,
                                     groups[i].first};
              s.total[t][next] += Wide(groups[i].count) * groups[j].count *
                                  groups[k].count * groups[l].count *
                                  groups[m].count;
              ++s.cases;
            }
          }
        }
      }
  };
  auto batch = [&](auto &fn) {
    vector<thread> tasks;
    for (int h = 0; h < 7; h++)
      tasks.emplace_back([&, h]() {
        for (int i = h; i < N; i += 7)
          fn(i);
      });
    for (auto &t : tasks)
      t.join();
  };
  batch(triple);
  batch(four);
  for (auto &s : results)
    s.solved = 0;
  batch(five);
#ifdef MEASURE_DIGITS
  vector<int> order(N);
  vector<Pair> sums(N);
  for (int i = 0; i < N; i++) {
    order[i] = i;
    for (auto &row : mass)
      for (int j = 0; j < 2; j++)
        sums[i][j] += row[i][j];
  }
  stable_sort(order.begin(), order.end(),
              [&](int a, int b) { return sums[a][1] > sums[b][1]; });
  priority.resize(N);
  for (int i = 0; i < N; i++)
    priority[order[i]] = i;
  batch(five);
  for (int i = 0; i < N; i++) {
    Pair hit = {};
    for (auto &row : firstHit)
      for (int j = 0; j < 2; j++)
        hit[j] += row[i][j];
    int k = order[i];
    cout << k << " " << groups[k].first << " " << groups[k].count;
    for (auto a : {sums[k][0], sums[k][1], hit[0], hit[1]}) {
      cout << " ";
      print(a);
    }
    cout << "\n";
  }
  return 0;
#endif
  Stats all;
  for (auto &s : results) {
    all.cases += s.cases;
    all.solved += s.solved;
    all.minimal += s.minimal;
    for (int i = 1; i <= 4; i++)
      for (int j = 1; j <= i; j++) {
        if (!all.total[i][j])
          all.sample[i][j] = s.sample[i][j];
        all.total[i][j] += s.total[i][j];
      }
  }
  cout << all.cases << " " << all.solved << " " << all.minimal << "\n";
  for (int i = 1; i <= 4; i++)
    for (int j = 1; j <= i; j++) {
      cout << i << " " << j << " ";
      print(all.total[i][j]);
      for (auto b : all.sample[i][j])
        cout << " " << b;
      cout << "\n";
    }
}
