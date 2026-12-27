// Find all binary centre disclosures attaining the five angular sizes.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using mask = uint32_t;
using List = array<mask, 32>;

constexpr int k[] = {8, 16, 11, 11, 10};
constexpr mask bit(int i) { return mask{1} << i; }
mask shell[32][5];
unsigned long long visited[33], rejects[10];

// Every clique containing z requires the remaining vertices among its
// neighbours.
bool clique(const List &edge, mask vertices, int goal) {
  if (goal <= 1)
    return popcount(vertices) >= goal;
  while (popcount(vertices) >= goal) {
    int z = -1, best = 33;
    for (mask x = vertices; x; x &= x - 1) {
      int j = countr_zero(x);
      int d = popcount(edge[j] & vertices);
      if (d < best) {
        best = d;
        z = j;
        if (d < goal - 1)
          break;
      }
    }
    if (best >= goal - 1) {
      if (best == popcount(vertices) - 1)
        return true;
      if (clique(edge, vertices & edge[z], goal - 1))
        return true;
    }
    vertices ^= bit(z);
  }
  return false;
}
// Exact k-colouring by identification or separation of two non-neighbours.
// Drop low-degree vertices. A universal vertex consumes a whole colour.
// A vertex with smaller open neighbourhood can copy the other's colour.
bool paint(List e, mask v, int count) {

  while (true) {
    int n = popcount(v);
    if (n <= count)
      return true;
    if (count == 0)
      return false;
    int a = -1, b = -1, best = -1;
    bool again = false;
    for (mask w = v; w; w &= w - 1) {
      int i = countr_zero(w);
      mask adj = e[i] & v;
      int d = popcount(adj);
      if (d < count || d == n - 1) {
        v ^= bit(i);
        if (d == n - 1)
          --count;
        again = true;
        break;
      }
      for (mask y = (w & ~adj) & ~bit(i); y; y &= y - 1) {
        int j = countr_zero(y);
        mask common = adj & e[j];
        if (common == adj || common == (e[j] & v)) {
          v ^= bit(common == adj ? i : j);
          again = true;
          break;
        }
        int h = popcount(common);
        if (h > best) {
          a = i;
          b = j;
          best = h;
        }
      }
      if (again)
        break;
    }
    if (again)
      continue;
    assert(a >= 0 && b >= 0);
    // Try equal colours, then require unequal ones. If count-1 mutually
    // adjacent vertices see both, separation has no available colours.
    List fold = e;
    fold[a] |= e[b];
    for (mask f = e[b] & v; f; f &= f - 1)
      fold[countr_zero(f)] |= bit(a);
    if (paint(fold, v ^ bit(b), count))
      return true;
    if (best >= count - 1 && clique(e, v & e[a] & e[b], count - 1))
      return false;
    e[a] |= bit(b);
    e[b] |= bit(a);
  }
}
struct Info {
  List edges[5];
  mask V[5];
  int add(int j) {
    // Radius five has an unconditional ten-colouring in shells.py.
    for (int i : {0, 2, 1, 3}) {
      mask f = shell[j][i];
      if (!f)
        continue;
      for (mask x = f; x; x &= x - 1) {
        int v = countr_zero(x);
        edges[i][v] |= f ^ bit(v);
      }
      V[i] |= f;
      if (clique(edges[i], V[i], k[i] + 1))
        return i;
      if (!paint(edges[i], V[i], k[i]))
        return i + 5;
    }
    return -1;
  }
};
// A failed prefix has only failed extensions. Fix the bit at label one to zero.
void scan(int h, const Info &a, const Info &b, mask y) {
  visited[h]++;
  if (h == 32) {
    cout << y << "\n";
    return;
  }
  int i = h;
  Info tmp = a;
  int t = tmp.add(i);
  if (t < 0)
    scan(h + 1, tmp, b, y);
  else
    rejects[t]++;
  if (h) {
    tmp = b;
    t = tmp.add(i);
    if (t < 0)
      scan(h + 1, a, tmp, y | bit(i));
    else
      rejects[t]++;
  }
}
int main() {
  for (int i = 0; i < 32; ++i) {

    for (int j = 0; j < 5; ++j)
      cin >> shell[i][j];
    assert(cin);
  }
  scan(0, Info{}, Info{}, 0);
  cout << "V";
  for (auto i : visited)
    cout << " " << i;
  cout << "\n";
  cout << "R";
  for (auto i : rejects)
    cout << " " << i;
  cout << "\n";
}
