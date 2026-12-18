// Distances, join schedules and open-ball relaxations in the actual graph.
#define COMPOSITION_REGIONS_LIBRARY
#include "../eight/regions.cpp"
#include <array>
constexpr int N = 32768;
int norm(int x) { return x >= N ? x ^ 65535 : x; }
int main() {
  int k, m, total;
  std::cin >> k >> m >> total;
  std::vector<int> roots(k);
  for (auto &r : roots)
    std::cin >> r;
  Graph g(N), half[2] = {Graph(256), Graph(256)};
  std::vector<int> portals;
  for (int i = 0; i < m; i++) {
    int mask, s;
    std::cin >> mask >> s;
    bool cross = (mask & 255) && (mask >> 8);
    for (int x = 0; x < N; x++)
      if ((x & mask) == s || (x & mask) == (s ^ mask)) {
        g[x].push_back(norm(x ^ mask));
        if (cross)
          portals.push_back(x);
      }
    if (!cross) {
      int which = mask > 255;
      mask >>= 8 * which;
      s >>= 8 * which;
      for (int x = 0; x < 256; x++)
        if ((x & mask) == s || (x & mask) == (s ^ mask))
          half[which][x].push_back(x ^ mask);
    }
  }
  Graph orient[2];
  for (int i = 0; i < 2; i++)
    for (int x = 0; x < 256; x++)
      orient[i].push_back(distances(half[i], x));
  // Use either no crossing or a vertex incident with one. Both sides
  // of a shortest path through such a vertex are full graph geodesics.
  Graph ds;
  if (total)
    for (int p : portals)
      ds.push_back(distances(g, p));
  auto d = [&](int a, int b) {
    auto local = [&](int v) {
      return orient[0][a & 255][v & 255] + orient[1][a >> 8][v >> 8];
    };
    int value = std::min(local(b), local(65535 ^ b));
    for (auto &v : ds)
      value = std::min(value, v[a] + v[b]);
    return value;
  };
  std::vector<int> radius(N, 100);
  for (int p : roots) {
    auto row = distances(g, p);
    for (int i = 0; i < N; i++)
      radius[i] = std::min(radius[i], row[i]);
  }
  for (int z = 0; z < total; z++) {
    char row[17][17] = {};
    int ts[17] = {};
    for (int i = 1; i <= 16; i++)
      std::cin >> ts[i];
    for (int i = 1; i <= 16; i++) {
      int x = ts[i];
      row[i][0] = row[0][i] = radius[x];
      for (int j = 1; j < i; j++) {
        int v = ts[j];
        row[i][j] = row[j][i] = std::min(d(x, v), radius[x] + radius[v]);
      }
    }
    std::cout.write(&row[0][0], 289);
  }
  std::cout.flush();
  // Additional requests. Paths use both setup centres before contraction.
  int op;
  while (std::cin >> op) {
    std::vector<int> ts(16);
    for (int &v : ts)
      std::cin >> v;
    if (op == 3) {
      auto row = distances(g, ts[0]);
      for (int i = 0; i < N; i++)
        std::cout.put(char(std::min(row[i], radius[i] + radius[ts[0]])));
      continue;
    }
    if (op == 1) {
      auto dist = radius;
      Path path;
      for (;;) {
        int t = -1;
        for (int x : ts)
          if (dist[x] && (t < 0 || dist[x] < dist[t]))
            t = x;
        if (t < 0)
          break;
        Path chain;
        int v = t;
        while (dist[v]) {
          for (int x : g[v])
            if (dist[x] + 1 == dist[v]) {
              chain.emplace_back(x, v);
              v = x;
              break;
            }
        }
        std::queue<int> q;
        for (auto it = chain.rbegin(); it != chain.rend(); it++) {
          path.push_back(*it);
          dist[it->second] = 0;
          q.push(it->second);
        }
        while (!q.empty()) {
          int x = q.front();
          q.pop();
          for (int y : g[x])
            if (dist[y] > dist[x] + 1) {
              dist[y] = dist[x] + 1;
              q.push(y);
            }
        }
      }
      std::cout << path.size();
      for (auto [x, v] : path)
        std::cout << " " << x << " " << v;
      std::cout << std::endl;
    } else {
      // Open balls of radii chosen to keep the groups separated.
      std::vector<int> owner(N, -1);
      for (int i = 0; i < 16; ++i) {
        int r;
        std::cin >> r;
        assert(r <= radius[ts[i]]);
        auto row = distances(g, ts[i]);
        for (int x = 0; x < N; x++)
          if (row[x] < r) {
            assert(owner[x] == -1 || owner[x] == i / 8);
            owner[x] = i / 8;
          }
      }
      for (int block = 0; block < 2; block++) {
        std::vector<int> ids(N), targets;
        int count = 1;
        for (int x = 0; x < N; x++)
          if (owner[x] == block)
            ids[x] = count++;
        Graph local(count);
        for (int x = 0; x < N; x++)
          if (ids[x])
            for (int y : g[x]) {
              assert(owner[y] == -1 || owner[y] == block);
              local[ids[x]].push_back(ids[y]);
              if (!ids[y])
                local[0].push_back(ids[x]);
            }
        for (int i = 0; i < 8; i++) {
          int v = ids[ts[8 * block + i]];
          if (v)
            targets.push_back(v);
        }
        std::cout << count - 1 << " "
                  << (targets.empty() ? 0 : price(local, targets)) << " ";
      }
      std::cout << std::endl;
    }
  }
}
