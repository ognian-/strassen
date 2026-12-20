// Actual 47 addressed observations and three lifted flags as in XXIV.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main archived_rdic_main
#include "../twentythree/rdic.cpp"
#undef main
#pragma GCC diagnostic pop
constexpr int N = 47;
using Table = array<array<int, N>, N>;
struct Query {
  U missing;
  int left, right;
  unsigned allowed;
};
vector<Query> requests;
unsigned win(const Prices &p) {
  int m = *min_element(p.begin(), p.end());
  unsigned ans = 0;
  for (int i = 0; i < 30; i++)
    ans |= unsigned(p[i] == m) << i;
  return ans;
}
using Actions = array<int, 3>;
struct Future {
  Actions regret;
  int child[3][3];
};
Future pricefuture(const Table &a, int x, int y, int z, int h) {
  Future f;
  int v[4] = {x, y, z, h};
  int m = 1000000000;
  for (int i = 0; i < 3; i++) {
    int u = v[(i + 1) % 3], w = v[(i + 2) % 3];
    int b = a[u][w], c = a[u][h], d = a[w][h];
    f.regret[i] = min(b, min(c, d));
    f.child[i][0] = b;
    f.child[i][1] = c;
    f.child[i][2] = d;
    m = min(m, f.regret[i]);
  }
  for (int i = 0; i < 3; i++) {
    f.regret[i] -= m;
    for (int j = 0; j < 3; j++)
      f.child[i][j] -= m;
  }
  return f;
}
int actions(const Actions &r) {
  int p = *min_element(r.begin(), r.end());
  return (r[0] == p) + 2 * (r[1] == p) + 4 * (r[2] == p);
}
struct Summary {
  int first = -1;
  int occur = 0;
  void add(int i) {
    if (first < 0)
      first = i;
    occur++;
  }
};
struct Questions {
  Summary queries[4];
  void add(int intersection, int forced, bool impossible, int i) {
    int n = impossible ? 3 : intersection ? 0 : forced == 7 ? 2 : 1;
    queries[n].add(i);
  }
};
struct Lens {
  int shared = 7, singletons = 0;
  bool impossible = false;
  void step(int a) {
    shared &= a;
    if (!a)
      impossible = true;
    if (!(a & (a - 1)))
      singletons |= a;
  }
};
vector<Future> original;
void analyze(const Table &a, int id) {
  int t = 0, b = 0;
  Summary blind, exact, common, bill, late, hard;
  Questions q[4];
  int worst = 0, disclosed = 0;
  for (int x = 0; x < N; x++)
    for (int y = x + 1; y < N; y++)
      for (int z = y + 1; z < N; z++, t++) {
        Actions left{}, right{};
        Lens lenses[4];
        for (int h = 0; h < N; h++)
          if (h != x && h != y && h != z) {
            Future v = pricefuture(a, x, y, z, h);
            if (!id)
              original.push_back(v);
            const auto &u = original[b];
            int early[4] = {};
            int best = 1000000000;
            for (int i = 0; i < 3; i++) {
              left[i] = max(left[i], u.regret[i]);
              right[i] = max(right[i], v.regret[i]);
              int e = max(u.regret[i], v.regret[i]);
              int r = 1000000000;
              for (int j = 0; j < 3; j++)
                r = min(r, max(u.child[i][j], v.child[i][j]));
              early[0] |= (e == 0) << i;
              early[1] |= (e <= 63) << i;
              early[2] |= (r == 0) << i;
              early[3] |= (r <= 63) << i;
              best = min(best, e);
            }
            for (int j = 0; j < 4; j++)
              lenses[j].step(early[j]);
            if (!early[0])
              late.add(b);
            if (!early[2])
              hard.add(b);
            disclosed = max(disclosed, best);
            b++;
          }
        for (int j = 0; j < 4; j++) {
          auto &v = lenses[j];
          q[j].add(v.shared, v.singletons, v.impossible, t);
        }
        int i = actions(left), j = actions(right);
        int lm = *min_element(left.begin(), left.end()),
            rm = *min_element(right.begin(), right.end());
        if (!(i & j))
          blind.add(t);
        if (i != j)
          exact.add(t);
        if ((lm == 0 ? i : 0) != (rm == 0 ? j : 0))
          common.add(t);
        if (lm != rm)
          bill.add(t);
        int extra = 1000000000;
        for (int k = 0; k < 3; k++)
          extra = min(extra, max(left[k] - lm, right[k] - rm));
        worst = max(worst, extra);
      }
  cout << "result " << id << " " << worst << " " << disclosed;
  for (auto &v : {blind, exact, common, bill, late, hard})
    cout << " " << v.occur << " " << v.first;
  for (auto &v : q)
    for (auto &s : v.queries)
      cout << " " << s.occur << " " << s.first;
  cout << "\n";
}
int main() {
  for (int i = 0; i < 18; i++) {
    int n;
    cin >> n;
    for (int j = 0; j < n; j++) {
      Row r;
      cin >> r.a >> r.b >> r.c;
      charts[i].push_back(r);
    }
    if (i < 6) {
      start[i + 1] = start[i] + n;
      block[i] = ((U(1) << n) - 1) << start[i];
    }
  }
  U forced;
  cin >> forced;
  full = (U(1) << N) - 1;
  auto take = [&](int i, int j, U missing) {
    auto p = evaluate(full ^ missing);
    requests.push_back({missing, i, j, win(p)});
  };
  take(-1, -1, 0);
  for (int i = 0; i < N; i++)
    take(-1, i, U(1) << i);
  for (int i = 0; i < N; i++)
    for (int j = i + 1; j < N; j++)
      take(i, j, (U(1) << i) | (U(1) << j));
  map<vector<int>, int> lookup;
  vector<Table> archive;
  long long effort = 0;
  auto price = [&](U m) {
    vector<int> regrets;
    Table a{};
    int mode = 2;
    for (auto q : requests) {
      auto p = evaluate(m & ~q.missing);
      effort++;
      unsigned w = win(p);
      if (!(w & q.allowed))
        return;
      if (w != q.allowed)
        mode = 1;
      if (q.left < 0)
        continue;
      int g = p[0] - *min_element(p.begin(), p.end());
      a[q.left][q.right] = a[q.right][q.left] = g;
      regrets.push_back(g);
    }
    auto [it, ok] = lookup.try_emplace(regrets, lookup.size());
    if (ok) {
      archive.push_back(a);
      cout << "costs " << it->second;
      for (auto v : regrets)
        cout << " " << v;
      cout << "\n";
    }
    cout << "keep " << m << " " << mode << " " << it->second << "\n";
  };
  price(full);
  for (int code = 0; code < (1 << 19) - 1; code++) {
    U m = forced, bits = full ^ forced;
    for (int j = 0; bits; j++, bits &= bits - 1)
      if (code >> j & 1)
        m |= bits & -bits;
    price(m);
  }
  cout << "work " << effort << " " << lookup.size() << endl;
  for (int i = 0; i < (int)archive.size(); i++)
    analyze(archive[i], i);
}
