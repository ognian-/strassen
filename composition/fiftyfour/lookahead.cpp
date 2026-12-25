// Track only signed labels still capable of a return at length 28.
// A second bound also checks the remaining number of geometrically
// legal rotations, with target and first-return constraints intact.
#define main archived_obligation_test
#include "obligations.cpp"
#undef main
namespace {
using Row = array<int, 4>;
constexpr int vertices = N * 2;
using Score = array<int8_t, 2>;
using Six = array<Score, 6>;
struct Shelf {
  vector<Row> arc;
  vector<Six> costs;
  array<array<bool, 6>, vertices> good{};
};
struct Arrive {
  array<uint64_t, 6> count{}, example{};
};
constexpr int address(int i, int v, bool tag) {
  return vertices * i + v * 2 + tag;
}
struct Analysis {
  array<Shelf, 29> R;
  Analysis(const Machine &M) {
    map<vector<int>, int> live;
    live[{0, 1, 2, 3, 4, 5, 6, 7}] = 0;
    for (int k = 0; k < 28; k++) {
      auto &L = R[k];
      L.arc.resize(live.size());
      map<vector<int>, int> T;
      for (auto &[U, i] : live)
        for (int t = 0; t < 4; t++) {
          vector<int> Q;
          for (int u : U) {
            int v = M.next[u][t];
            if (M.d[v] == 27 - k)
              Q.push_back(v);
          }
          sort(Q.begin(), Q.end());
          int j = -1;
          if (!Q.empty())
            j = T.emplace(Q, int(T.size())).first->second;
          L.arc[i][t] = j;
        }
      live = move(T);
    }
    assert(live.size() == 48);
  }
  void back(const Graph &G, int k) {
    auto &A = R[k];
    auto &B = R[k + 1];
    A.costs.resize(A.arc.size() * vertices);
    const bool terminal = k == 27;
    for (int v = 0; v < N; v++)
      for (int tag = 0; tag < 2; tag++) {
        unsigned allow = 0;
        for (int e = 0; e < 6; e++) {
          auto a = G.V[v][e];
          if (terminal
                  ? (a.dst == G.root && tag)
                  : (a.dst != G.root &&
                     B.good[address(0, a.dst, tag || a.dst == G.goal)][a.back]))
            allow |= 1U << e;
        }
        for (int b = 0; b < 6; b++)
          A.good[address(0, v, tag)][b] = allow & ~(1U << b);
      }
    for (int i = 0; i < int(A.arc.size()); i++)
      for (int v = 0; v < N; v++)
        for (int tag = 0; tag < 2; tag++) {
          int hi[2] = {}, second[2] = {}, best[2] = {};
          for (int e = 0; e < 6; e++) {
            auto a = G.V[v][e];
            int j = A.arc[i][a.t];
            if (j < 0 ||
                (terminal ? (a.dst != G.root || !tag) : a.dst == G.root))
              continue;
            Score U = terminal
                          ? Score{0, 0}
                          : B.costs[address(j, a.dst, tag || a.dst == G.goal)]
                                   [a.back];
            for (int p = 0; p < 2; p++) {
              int y = 1 + int(U[p]);
              if (y > hi[p]) {
                second[p] = hi[p];
                hi[p] = y;
                best[p] = e;
              } else if (y > second[p])
                second[p] = y;
            }
          }
          auto &table = A.costs[address(i, v, tag)];
          for (int b = 0; b < 6; b++) {
            for (int p = 0; p < 2; p++)
              table[b][p] = int8_t(best[p] == b ? second[p] : hi[p]);
            if (!A.good[address(0, v, tag)][b])
              table[b][1] = -1;
            assert(table[b][1] <= table[b][0]);
          }
        }
  }
  void report(const Graph &G) {
    for (int k = 27; k > 0; k--)
      back(G, k);
    vector<Arrive> C(R[1].costs.size());
    for (int e = 0; e < 6; e++) {
      auto a = G.V[G.root][e];
      int i = R[0].arc[0][a.t];
      assert(i >= 0);
      auto &u = C[address(i, a.dst, a.dst == G.goal)];
      u.count[a.back] = 1;
      u.example[a.back] = e + 1;
    }
    for (int k = 1; k <= 27; k++) {
      auto &A = R[k];
      uint64_t valid = 0, success = 0, returns = 0;
      uint64_t dist[2][29] = {}, witness[2][29] = {};
      vector<Arrive> D(R[k + 1].costs.size());
      for (int q = 0; q < int(C.size()); q++) {
        auto &z = C[q];
        uint64_t total =
            accumulate(z.count.begin(), z.count.end(), uint64_t(0));
        if (!total)
          continue;
        int v = (q % vertices) >> 1, i = q / vertices, tag = q & 1;
        int first = -1, last = -1;
        valid += total;
        for (int b = 0; b < 6; b++)
          if (z.count[b]) {
            first = b;
            if (last < 0)
              last = b;
            auto m = A.costs[q][b];
            if (m[0] == 28 - k) {
              assert(m[1] == m[0]);
              success += z.count[b];
            } else
              for (int p = 0; p < 2; p++) {
                int l = 1 + m[p];
                assert(l >= 0 && l <= 28 - k);
                dist[p][l] += z.count[b];
                witness[p][l] = z.example[b];
              }
          }
        for (int e = 0; e < 6; e++) {
          auto a = G.V[v][e];
          int j = A.arc[i][a.t];
          if (j < 0 || total == z.count[e])
            continue;
          auto amount = total - z.count[e];
          if (k == 27) {
            if (a.dst == G.root && tag) {
              assert(UINT64_MAX - returns >= amount);
              returns += amount;
            }
            continue;
          }
          if (a.dst == G.root)
            continue;
          auto &u = D[address(j, a.dst, tag || a.dst == G.goal)];
          int b = first == e ? last : first;
          assert(b >= 0 && b != e);
          u.count[a.back] += amount;
          u.example[a.back] = z.example[b] * 5 + e - (b < e);
        }
      }
      C = move(D);
      cout << k << " " << A.arc.size() << " " << valid << " " << success << " "
           << returns;
      for (int p = 0; p < 2; p++) {
        int j = 28 - k;
        while (j >= 0 && !dist[p][j])
          j--;
        cout << " " << j << " " << (j < 0 ? 0 : witness[p][j]);
        for (int h = 0; h <= j; h++)
          cout << " " << dist[p][h];
      }
      cout << "\n";
    }
  }
};
} // namespace
int main() {
  Machine M;
  Analysis A(M);
  int count;
  cin >> count;
  while (count--) {
    Graph G(M);
    A.report(G);
  }
}
