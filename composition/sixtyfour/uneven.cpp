// Exhaust the odd support multiplicities without assuming an arrangement of
// roles.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <vector>
using namespace std;
using W = unsigned __int128;
using Word = array<int, 8>;
using Perm = array<uint16_t, 910>;
W read() {
  uint64_t a, b;
  cin >> a >> b;
  return (W(b) << 64) | a;
}
W G[2], cuts[2][910], row[910];
int support[910], opp[70];
vector<int> choices[70];
Perm moveBy[7];
vector<Perm> perms;
void build(Perm p, int i) {
  if (i == 8) {
    perms.push_back(p);
    return;
  }
  build(p, i + 1);
  for (int j = i - 1; j >= 0; j--) {
    // p after the adjacent transposition j acting on inputs.
    Perm u;
    for (int h = 0; h < 910; h++)
      u[h] = p[moveBy[j][h]];
    p = u;
    build(p, i + 1);
  }
}
bool accepted(const Word &w, int b) {
  bool seen[256] = {};
  W v[7];
  for (int j = 0; j < 7; j++)
    v[j] = cuts[b][w[j]];
  for (int k = 0; k < 72; k++) {
    int key = (G[b] >> k) & 1;
    for (int j = 0; j < 7; j++)
      key = 2 * key + int((v[j] >> k) & 1);
    if (seen[key])
      return false;
    seen[key] = true;
  }
  return true;
}
Word image(const Word &w, int t, bool fold) {
  Word r;
  for (int i = 0; i < 8; i++) {
    int u = perms[t][w[i]];
    r[i] = fold ? min(opp[u], u) : u;
  }
  sort(r.begin(), r.end());
  return r;
}

struct Half {
  W z;
  array<int, 4> a;
  int next;
};
Half table[28561];
int start[65536], pos;
uint64_t total[3] = {}, physical[3] = {}, trades[3] = {}, calls[3] = {},
         rep[3] = {};
Word roles;
int idx;

void half(const Word &s, int j, W z, const vector<int> &dispatch) {
  if (j == 4 || j == 8) {
    unsigned hash =
        ((uint64_t(z) ^ uint64_t(z >> 64)) * 0x9E3779B97F4A7C15ULL) >> 48;
    if (j == 4) {
      table[pos] = {z, {roles[0], roles[1], roles[2], roles[3]}, start[hash]};
      start[hash] = pos++;
    } else {
      for (int l = start[hash]; l >= 0; l = table[l].next) {
        auto &a = table[l];
        if (a.z != z || (s[3] == s[4] && a.a[3] >= roles[4]))
          continue;
        copy(a.a.begin(), a.a.end(), roles.begin());
        trades[idx] += dispatch.size();
        for (int t : dispatch) {
          Word r;
          for (int i = 0; i < 8; i++)
            r[i] = perms[t][roles[i]];
          for (int b = 0; b < 2; b++)
            if (accepted(r, b)) {
              sort(r.begin(), r.end());
              cout << "hit " << b;
              for (int u : r)
                cout << " " << u;
              cout << endl;
            }
        }
      }
    }
    return;
  }
  for (int u : choices[s[j]]) {
    if (j && s[j] == s[j - 1] && roles[j - 1] >= u)
      continue;
    roles[j] = u;
    half(s, j + 1, z ^ row[u], dispatch);
  }
}
void test(const Word &s, const vector<int> &dispatch) {
  rep[idx]++;
  physical[idx] += dispatch.size();
  fill(begin(start), end(start), -1);
  pos = 0;
  half(s, 0, 0, dispatch);
  for (int u : choices[s[4]]) {
    roles[4] = u;
    half(s, 5, row[u], dispatch);
  }
}
int main() {
  for (auto &g : G)
    g = read();
  for (int i = 0; i < 910; i++) {
    row[i] = read();
    for (auto &c : cuts)
      c[i] = read();
    cin >> support[i];
    choices[support[i]].push_back(i);
  }
  for (int &i : opp)
    cin >> i;
  for (auto &p : moveBy)
    for (auto &u : p)
      cin >> u;

  Perm id;
  for (int i = 0; i < 910; i++)
    id[i] = i;
  build(id, 1);
  assert(perms.size() == 40320);
  set<Word> seen;
  Word w;
  while (cin >> idx) {
    for (int &i : w)
      cin >> i;
    total[idx]++;
    if (seen.count(w))
      continue;
    calls[idx]++;
    vector<int> stabilizer;
    for (int j = 0; j < 40320; j++) {
      auto y = image(w, j, true);
      seen.insert(y);
      if (y == w)
        stabilizer.push_back(j);
    }
    set<Word> lifted;
    for (int mask = 0; mask < 256; mask++) {
      auto s = w;
      for (int i = 0; i < 8; i++)
        if (mask >> i & 1)
          s[i] = opp[s[i]];
      sort(s.begin(), s.end());
      bool even = true;
      for (int i = 0; i < 8; i += 2)
        if (s[i] != s[i + 1])
          even = false;
      if (even || lifted.count(s))
        continue;
      int repeats = 0;
      for (int j : stabilizer) {
        auto y = image(s, j, false);
        lifted.insert(y);
        if (y == s)
          repeats++;
      }
      map<Word, int> maps;
      vector<int> send;
      for (int j = 0; j < 40320; j++) {
        if (maps.emplace(image(s, j, false), j).second)
          send.push_back(j);
      }
      assert(repeats * send.size() == 40320);
      test(s, send);
    }
  }
  assert(seen.size() == total[0] + total[1] + total[2]);
  for (int j = 0; j < 3; j++)
    cout << "count " << j << " " << total[j] << " " << calls[j] << " " << rep[j]
         << " " << physical[j] << " " << trades[j] << endl;
}
