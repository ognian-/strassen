// Terminal substitutions into the full anonymous decision DAG, in integer
// units.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
struct Move {
  int a;
  vector<pair<int, int>> replies;
};
struct Vertex {
  int flags, mark;
  vector<Move> moves;
};
int main() {
  int n, r;
  cin >> n >> r;
  assert(0 <= r && r < n);
  vector<Vertex> G(n);
  for (auto &t : G) {
    int l;
    cin >> t.flags >> t.mark >> l;
    t.moves.resize(l);
    for (auto &m : t.moves) {
      int s;
      cin >> m.a >> s;
      m.replies.resize(s);
      for (auto &[i, z] : m.replies)
        cin >> i >> z;
    }
  }
  int p, u, v, d, w, A, B, h, l;
  vector<int> V(n);
  while (cin >> p >> u >> v >> d >> w >> A >> B >> h >> l) {
    int costs[3] = {9 * w, 8 * w, p};
    int flag[3] = {u, v, 4 * w};
    int j = 0;
    for (auto &t : G) {
      if (t.mark >= 0) {
        V[j++] = t.flags == 0 ? A : t.flags == 1 ? B : (t.mark ? l : h);
        continue;
      }
      int y = 1000000000;
      for (auto &m : t.moves) {
        int z = 0;
        for (auto [i, b] : m.replies) {
          assert(i < j);
          z = max(z, V[i] + (b == 0                    ? d
                             : b == -2 && t.flags == 2 ? flag[m.a]
                                                       : 0));
        }
        y = min(y, costs[m.a] + z);
      }
      V[j++] = y;
    }
    cout << V[r] << "\n";
  }
}
