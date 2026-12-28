/* Balanced walks through n=5. Edges and triangle indices are zero-based. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { E = 240, V = 91, S = 15, T = 96, M = 8, C = 48, N = 756756 };

typedef unsigned char Byte;
typedef struct {
  Byte edges[S], word[S];
} Walk;
typedef struct {
  int k;
  signed char cut[C];
} Row;
typedef struct {
  int k;
  signed char cut[C * S];
} Readout;

static int length, total, m;
static int edge[V][3], dest[E], face[T][3], count[E], size[2], served[2][M + 1];
static int touched[2][T], pairs[2][T][T], missing[2][T], tables[2], demands[2];
static int includes[2][M][T], duo[2], unmet[2], refused[2];
static int record[2][M][2][S], witness[2][T];
static Row ray[2][M][E];
static Walk walk[N];
static Byte path[S];

static int number(void) {
  int u;
  int ok = scanf("%d", &u);
  assert(ok == 1);
  return u;
}

static void generate(int i, int v, int left[3]) {
  if (i == length) {
    assert(total < N && v == 0);
    Walk *w = &walk[total++];
    memcpy(w->word, path, length);
    for (int j = 0; j < length; j++) {
      int k = j;
      while (k && w->edges[k - 1] > path[j]) {
        w->edges[k] = w->edges[k - 1];
        --k;
      }
      w->edges[k] = path[j];
    }
    return;
  }
  for (int u = 0; u < 3; u++) {
    if (!left[u])
      continue;
    --left[u];
    int e = edge[v][u];
    assert(e >= 0);
    path[i] = e;
    generate(i + 1, dest[e], left);
    ++left[u];
  }
}

static int compare(const void *p, const void *q) {
  return memcmp(p, q, sizeof(Walk));
}

/* Normalize a necklace. Signed ray labels use unsigned byte order here. */
static void cycle(Byte *x, int n) {
  int at = 0;
  for (int i = 1; i < n; i++) {
    if (x[i] > x[at])
      continue;
    int j = 0;
    while (j < n && x[(i + j) % n] == x[(at + j) % n])
      ++j;
    if (j < n && x[(i + j) % n] < x[(at + j) % n])
      at = i;
  }
  if (at) {
    Byte tmp[C * S];
    memcpy(tmp, x, at);
    memmove(x, x + at, n - at);
    memcpy(x + n - at, tmp, at);
  }
}

static void readout(Readout *r, const Byte *w, Row *panel, int free) {
  int k = 0;
  for (int j = 0; j < length; j++) {
    const Row *p = &panel[w[j]];
    for (int i = 0; i < p->k; i++) {
      int x = p->cut[i];
      if (k && r->cut[k - 1] == -x)
        --k;
      else
        r->cut[k++] = x;
    }
  }
  if (free) {
    int a = 0;
    while (2 * a < k && r->cut[a] == -r->cut[k - a - 1])
      ++a;
    k -= 2 * a;
    if (a)
      memmove(r->cut, r->cut + a, k);
    cycle((Byte *)r->cut, k);
  }
  r->k = k;
}

static int separates(Walk *w, int h, int *label, int free, int menu,
                     Readout *r) {
  for (int i = 0; i < h; i++) {
    readout(r + i, w[i].word, ray[free][menu], free);
    for (int j = 0; j < i; j++) {
      if (label[i] != label[j] && r[i].k == r[j].k &&
          !memcmp(r[i].cut, r[j].cut, r[i].k)) {
        duo[0] = j;
        duo[1] = i;
        return 0;
      }
    }
  }
  return 1;
}

static int collapse(Walk *w, int h, int *label, int free, int *t, Byte x[][S]) {
  for (int i = 0; i < h; i++) {
    int k = 0;
    for (int j = 0; j < length; j++) {
      Byte e = w[i].word[j];
      if (e != t[0] && e != t[1] && e != t[2])
        x[i][k++] = e;
    }
    if (free)
      cycle(x[i], k);
    for (int j = 0; j < i; j++) {
      if (label[i] != label[j] && !memcmp(x[i], x[j], k))
        return 1;
    }
  }
  return 0;
}

static void classify(Walk *w, int h, int free) {
  int label[h], n = 0;
  Byte x[h][S];
  for (int i = 0; i < h; i++) {
    label[i] = i;
    if (free) {
      memcpy(x[i], w[i].word, length);
      cycle(x[i], length);
      for (int j = 0; j < i; j++)
        if (!memcmp(x[i], x[j], length)) {
          label[i] = label[j];
          break;
        }
    }
    n += label[i] == i;
  }
  if (n == 1) {
    served[free][0] += h;
    return;
  }
  tables[free]++;
  int selected[T], k = 0;
  for (int a = 0; a < m; a++) {
    int *t = face[a];
    if (count[t[0]] && count[t[1]] && count[t[2]] &&
        collapse(w, h, label, free, t, x))
      selected[k++] = a;
  }
  demands[free] += k > 0;
  Readout r[h];
  int i = 0, hit = 0;
  for (; i < size[free]; i++) {
    int complete = 1;
    for (int j = 0; j < k; j++)
      if (!includes[free][i][selected[j]])
        complete = 0;
    if (complete)
      hit = 1;
    if (separates(w, h, label, free, i, r)) {
      assert(complete);
      break;
    }
    if (!refused[free]) {
      for (int side = 0; side < 2; side++)
        for (int t = 0; t < length; t++)
          record[free][i][side][t] = w[duo[side]].word[t];
    }
  }
  if (i == size[free]) {
    if (!refused[free]) {
      for (int j = 0; j < k; j++)
        witness[free][selected[j]] = 1;
    }
    refused[free]++;
    unmet[free] += !hit;
  }
  served[free][i] += h;
  for (int j = 0; j < k; j++) {
    int a = selected[j];
    touched[free][a]++;
    if (i == size[free])
      missing[free][a]++;
    for (int u = 0; u < k; u++)
      pairs[free][a][selected[u]]++;
  }
}

int main(void) {
  int n = number(), e = number();
  assert(n >= 3 && n <= 5 && e <= E);
  length = 3 * n;
  m = 6 * (n - 1) * (n - 1);
  for (int i = 0; i < V; i++)
    for (int j = 0; j < 3; j++)
      edge[i][j] = -1;
  for (int i = 0; i < e; i++) {
    int v = number(), d = number();
    edge[v][d] = i;
    dest[i] = number();
  }
  for (int a = 0; a < m; a++)
    for (int i = 0; i < 3; i++)
      face[a][i] = number();
  for (int f = 0; f < 2; f++) {
    size[f] = number();
    assert(size[f] >= 1 && size[f] <= M);
    for (int j = 0; j < size[f]; j++) {
      for (int i = 0; i < m; i++)
        includes[f][j][i] = number();
      for (int i = 0; i < e; i++) {
        Row *p = &ray[f][j][i];
        p->k = number();
        assert(p->k >= 0 && p->k <= C);
        for (int k = 0; k < p->k; k++)
          p->cut[k] = number();
      }
    }
  }
  int left[3] = {n, n, n};
  generate(0, 0, left);
  qsort(walk, total, sizeof(Walk), compare);
  int classes = 0, largest = 0;
  for (int i = 0; i < total;) {
    int j = i + 1;
    while (j < total && !memcmp(walk[i].edges, walk[j].edges, length))
      ++j;
    if (j - i > largest)
      largest = j - i;
    if (j - i > 1) {
      for (int u = 0; u < length; u++)
        count[walk[i].edges[u]] = 1;
      for (int f = 0; f < 2; f++)
        classify(walk + i, j - i, f);
      for (int u = 0; u < length; u++)
        count[walk[i].edges[u]] = 0;
    } else {
      for (int f = 0; f < 2; f++)
        served[f][0]++;
    }
    classes++;
    i = j;
  }
  printf("%d %d %d\n", total, classes, largest);
  for (int f = 0; f < 2; f++) {
    printf("%d %d %d %d", tables[f], demands[f], refused[f], unmet[f]);
    for (int i = 0; i <= size[f]; i++)
      printf(" %d", served[f][i]);
    puts("");
    if (refused[f]) {
      for (int j = 0; j < m; j++)
        printf("%d ", witness[f][j]);
      puts("");
      for (int i = 0; i < size[f]; i++)
        for (int side = 0; side < 2; side++) {
          for (int t = 0; t < length; t++)
            printf("%d ", record[f][i][side][t]);
          puts("");
        }
    }
    for (int i = 0; i < m; i++) {
      printf("%d %d", touched[f][i], missing[f][i]);
      for (int j = 0; j < m; j++)
        printf(" %d", pairs[f][i][j]);
      puts("");
    }
  }
  return 0;
}
