// Process the entire fourth-label exchange in one two-tree calculation.
#define XXI_ROTATIONS
#include "../nineteen/trees.cpp"
#include <bit>
using Avoid = array<unsigned, 8>;
Avoid V[8][N];
bool used[8][N];
vector<int> names[N];

const Avoid &recur(int s, int x) {
  Avoid &v = V[s][x];
  if (used[s][x])
    return v;
  used[s][x] = true;
  int d = dp[s][x];
  if (!d) {
    v.fill(~0u);
    return v;
  }
  v.fill(0);
  for (unsigned k = 0; k < g[x].size(); ++k) {
    int y = g[x][k];
    if (dp[s][y] + 1 != d)
      continue;
    int i = names[x][k];
    const auto &r = recur(s, y);
    for (int h = 0; h < 8; h++)
      if (!(h >> i & 1))
        v[h] |= r[h] & ~(1u << i);
  }
  for (int a = (s - 1) & s; a; a = (a - 1) & s)
    if (a < (s ^ a) && dp[a][x] + dp[s ^ a][x] == d) {
      const auto &l = recur(a, x), &r = recur(s ^ a, x);
      for (int h = 0; h < 8; h++)
        v[h] |= l[h] & r[h];
    }
  assert(v[0] >> 31);
  return v;
}

void setup(int p, int q, const vector<int> &labels) {
  assert(labels.size() <= 30);
  for (int x = 0; x < N; x++) {
    g[x].clear();
    names[x].clear();
  }
  for (unsigned i = 0; i < labels.size(); i++) {
    int m = labels[i];
    for (int x = 0; x < N; x++)
      if (!(m & x) || (m & x) == m) {
        g[x].push_back(norm(x ^ m));
        names[x].push_back(i);
      }
  }
  for (auto &a : used)
    fill(a, a + N, false);
  price(p, q);
}

int least(const Avoid &v, int i) {
  int w = 5;
  for (unsigned h = 0; h < 8; h++) {
    if (!(v[h] >> 31))
      w = min(w, popcount(h));
    if (!(v[h] >> i & 1))
      w = min(w, popcount(h) + 1);
  }
  return w == 5 ? 0 : w;
}
struct Record {
  int price;
  Avoid v;
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int p, q;
  while (cin >> p >> q) {
    vector<int> L(30), R(30);
    for (int &a : L)
      cin >> a;
    for (int &a : R)
      cin >> a;
    assert(equal(L.begin() + 2, L.end(), R.begin() + 2));
    vector<int> targets, choices;
    for (int i = 3; i < 30; i++)
      if (popcount((unsigned)L[i]) == popcount((unsigned)L[3]))
        choices.push_back(i);
    assert(choices.size() >= 2);
    for (int z = 0; z < N; z++)
      if (popcount((unsigned)(z ^ p)) == 8 && popcount((unsigned)(z ^ q)) == 8)
        targets.push_back(z);
    assert(targets.size() == 2450);
    vector<Record> left, right;
    setup(p, q, L);
    for (int z : targets)
      left.push_back({dp[7][z], recur(7, z)});
    setup(p, q, R);
    for (int z : targets)
      right.push_back({dp[7][z], recur(7, z)});
    setup(p, q, vector<int>(L.begin() + 2, L.end()));
    int equal = 0, common = 0;
    vector<int> score(30);
    for (unsigned i = 0; i < targets.size(); i++) {
      const auto &x = left[i], &y = right[i];
      int t = dp[7][targets[i]];
      assert((x.price == t) == bool(x.v[3] >> 31));
      assert((y.price == t) == bool(y.v[3] >> 31));
      if (x.price != y.price)
        continue;
      equal++;
      common += t == x.price;
      for (int j : choices)
        score[j] += least(x.v, j) - least(y.v, j);
    }
    cout << equal << " " << common;
    for (int j : choices)
      cout << " " << score[j];
    cout << "\n";
  }
}
