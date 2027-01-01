#define DIRECT_ONLY
#include "rightsets_pressure.cpp"

// The direct design has no compulsory prescriptions beyond paid names.
// Retain only final physical commitments for an independent replay.
using A = vector<int>;
int score(int x, int mode) {
  switch (mode % 3) {
  case 0:
    return degree[x] * 9 + incoming[x] + 2 * votes[x];
  case 1:
    return incoming[x] * 10 + degree[x] + 2 * votes[x];
  default:
    return 40 * votes[x] + incoming[x] + degree[x];
  }
}
pair<int, A> choose(A U, int mode) {
  stable_sort(U.begin(), U.end(),
              [&](int a, int b) { return score(a, mode) > score(b, mode); });
  int x = -1;
  A v;
  int tries = 0;
  for (int a : U) {
    auto D = choices(a, x < 0 ? N : v.size());
    if (x < 0 || D.size() < v.size()) {
      x = a;
      v = move(D);
    }
    if (v.empty() || ++tries >= (mode < 3 ? 10 : 4))
      break;
  }
  return {x, v};
}
int partner(int x, A const &U) {
  int best = -1000000, y = -1;
  int start = nn;
  for (int a : U)
    if (a != x) {
      unsigned common = width[x] & width[a];
      int gain = 0;
      while (common) {
        int l = countr_zero(common);
        common &= common - 1;
        int v = findP(edge[x][l]);
        if (v == findP(edge[a][l]))
          gain += color[v] >= 0 ? 8 : 1;
      }
      if (!gain)
        continue;
      if (force(x, a)) {
        int m = gain * 4 - (nn - start);
        if (m > best) {
          best = m;
          y = a;
        }
      }
      undo(start);
    }
  return y;
}
void reduce(int mode, vector<ii> &trace) {
  for (;;) {
    A U = border();
    if (U.empty())
      return;
    auto [x, V] = choose(U, mode);
    int y = mode >= 3 && mode < 6 ? partner(x, U) : -1;
    if (y >= 0) {
      bool ok = force(x, y);
      assert(ok);
      V = choices(findP(x));
    }
    int win = -1000000, j = -1;
    int start = nn;
    for (int q : V) {
      bool ok = assignTo(x, q);
      assert(ok);
      int moved = 0, joined = 0;
      for (int a : U) {
        if (color[findP(a)] >= 0)
          moved++;
        if (findP(a) != a)
          joined++;
      }
      int cost = nn - start, pressure = 0;
      for (int h = 0; h < int(U.size()) && h < 12; h++) {
        int z = findP(U[h]);
        if (color[z] < 0 && !anyColor(z))
          pressure++;
      }
      int m;
      switch (mode / 3) {
      case 0:
        m = 10 * moved + joined - cost - 400 * pressure;
        break;
      case 1:
        m = 15 * joined + 3 * moved - cost / 4 - 200 * pressure;
        break;
      default:
        m = 3 * moved - cost - 40 * pressure;
        break;
      }
      if (m > win) {
        j = q;
        win = m;
      }
      undo(start);
    }
    if (j == -1)
      j = freeColor();
    bool ok = assignTo(x, j);
    assert(ok);
    trace.emplace_back(id[x], j);
    if (y >= 0)
      trace.emplace_back(id[y], j);
  }
}
void pressure() {
  auto G = border();
  vector<ii> raw;
  for (int x : G)
    raw.emplace_back(choices(x).size(), x);
  sort(raw.begin(), raw.end());
  cout << countColors() << " " << raw.size();
  for (int h = 0; h < 4; h++) {
    auto [s, x] = raw[h];
    cout << " " << id[x] << " " << s;
    auto labels = choices(x);
    labels.push_back(freeColor());
    for (int j : labels) {
      bool ok = assignTo(x, j);
      assert(ok);
      auto witnesses = reserve(129);
      cout << " " << j << " " << countColors() << " " << witnesses.size();
      for (int z : witnesses)
        cout << " " << z;
      undo(0);
    }
  }
}
int main() {
  while (load()) {
    pressure();
    int l;
    cin >> l;
    vector<ii> prior(l);
    for (auto &[x, j] : prior)
      cin >> x >> j;
    int t = 0;
    // Find a suffix of the old solution to drop. The order here is a trial
    // order only. Failure of a sufficient exclusion test never proves success.
    int head = l;
    for (;;) {
      for (int i = 0; i < head; i++) {
        auto [x, j] = prior[i];
        bool ok = assignTo(x, j);
        assert(ok);
      }
      t = nn;
      reserve(129);
      int w = countColors();
      undo(t);
      if (head == l)
        cout << " " << w;
      if (w <= 128 || !head)
        break;
      undo(0);
      head = head * 3 / 4;
    }
    cout << " " << head;
    undo(0);
    int best = 1000;
    vector<ii> pins;
    for (int mode = 0; mode < 9; mode++) {
      vector<ii> T;
      if (mode >= 6)
        for (int i = 0; i < head; i++) {
          auto [x, j] = prior[i];
          bool ok = assignTo(x, j);
          assert(ok);
          T.emplace_back(id[x], j);
        }
      reduce(mode, T);
      int bill = countColors() + 1;
      cout << " " << bill;
      if (bill < best) {
        best = bill;
        pins = T;
      }
      undo(0);
    }
    cout << " " << pins.size();
    for (auto [x, j] : pins)
      cout << " " << x << " " << j;
    cout << endl;
  }
}
