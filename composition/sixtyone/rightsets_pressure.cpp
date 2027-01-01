// Use the same undoable deterministic equality closure as LX.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_placement
#include "../sixty/rightsets_colors.cpp"
#undef main
#pragma GCC diagnostic pop

bool load() {
  int tries;
  if (!(cin >> n >> tries))
    return false;
  assert(nn == 0);
  fill_n(code, N, -1);
  map<int, int> letters;
  for (int i = 0; i < n; ++i) {
    parent[i] = i;
    width[i] = 0;
    hint[i] = -1;
    votes[i] = 0;
    int z;
    cin >> id[i] >> color[i] >> z;
    if (color[i] >= 0)
      code[color[i]] = i;
    while (z--) {
      int j, k;
      cin >> j >> k;
      if (k > votes[i]) {
        hint[i] = j;
        votes[i] = k;
      }
    }
    cin >> z;
    while (z--) {
      int a, b;
      cin >> a >> b;
      if (!letters.count(a))
        letters[a] = letters.size();
      int l = letters[a];
      assert(l < 31);
      width[i] |= 1 << l;
      edge[i][l] = b;
    }
  }
  return true;
}
bool assignTo(int x, int c) {
  x = findP(x);
  if (code[c] >= 0)
    return force(x, code[c]);
  if (color[x] >= 0)
    return false;
  setp(code[c], x);
  setp(color[x], c);
  return true;
}
int freeColor() {
  int z = find(code, code + N, -1) - code;
  assert(z < N);
  return z;
}
int countColors() { return N - count(code, code + N, -1); }
bool anyColor(int x) {
  int t = nn;
  for (int k = 0; k < N; k++)
    if (code[k] >= 0) {
      bool ok = force(x, code[k]);
      undo(t);
      if (ok)
        return true;
    }
  return false;
}
vector<int> reserve(int stop = 500) {
  vector<int> mandatory;
  for (;;) {
    int old = mandatory.size();
    for (int x : border())
      if (!anyColor(x)) {
        mandatory.push_back(id[x]);
        bool ok = assignTo(x, freeColor());
        assert(ok);
        if (countColors() >= stop)
          return mandatory;
      }
    if (old == int(mandatory.size()))
      return mandatory;
  }
}

vector<int> choices(int x, size_t limit = N) {
  vector<int> out;
  int t = nn;
  for (int k = 0; k < N; k++)
    if (code[k] >= 0) {
      if (force(x, code[k]))
        out.push_back(k);
      undo(t);
      if (out.size() >= limit)
        break;
    }
  return out;
}
vector<ii> cascade() {
  vector<ii> out;
  while (countColors() == 128) {
    bool progress = false;
    for (int x : border()) {
      auto v = choices(x, 2);
      if (v.size() > 1)
        continue;
      out.emplace_back(id[x], v.empty() ? -1 : v[0]);
      if (v.empty())
        return out;
      bool ok = assignTo(x, v[0]);
      assert(ok);
      progress = true;
      break;
    }
    if (!progress)
      break;
  }
  return out;
}
void transplant() {
  int k, m;
  cin >> k >> m;
  vector<ii> requests(k);
  for (auto &p : requests)
    cin >> p.first >> p.second;
  for (int i = 0; i < m; i++) {
    int h;
    cin >> h;
    bool ok = true;
    while (h--) {
      int q;
      cin >> q;
      auto [x, c] = requests[q];
      if (ok)
        ok = assignTo(x, c);
    }
    if (!ok)
      cout << 0 << endl;
    else {
      int fixed = countColors();
      auto more = reserve();
      cout << fixed << " " << more.size();
      for (int x : more)
        cout << " " << x;
      auto V = cascade();
      cout << " " << V.size();
      for (auto [x, j] : V)
        cout << " " << x << " " << j;
      cout << endl;
    }
    undo(0);
  }
}

// Starting from one unrestricted-color feasible survivor, discard individually
// unnecessary requests while retaining a finite-palette exclusion proof.
void shrink() {
  int h;
  cin >> h;
  vector<array<int, 3>> R(h);
  for (auto &p : R)
    cin >> p[0] >> p[1] >> p[2];
  for (int i = 0; i < int(R.size()); i++) {
    for (int j = 0; j < int(R.size()); j++)
      if (i != j) {
        bool ok = assignTo(R[j][1], R[j][2]);
        assert(ok);
      }
    reserve(129);
    if (countColors() > 128) {
      R.erase(R.begin() + i);
      --i;
    }
    undo(0);
  }
  for (auto [q, x, c] : R) {
    bool ok = assignTo(x, c);
    assert(ok);
  }
  cout << R.size() << " " << countColors();
  for (auto [q, x, c] : R)
    cout << " " << q;
  auto V = reserve();
  assert(countColors() > 128);
  cout << " " << V.size();
  for (int x : V)
    cout << " " << x;
  cout << endl;
  undo(0);
}
#ifndef DIRECT_ONLY
int main() {
  while (load()) {
    transplant();
    shrink();
  }
}
#endif
