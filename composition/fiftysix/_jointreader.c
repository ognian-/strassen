/* Reuse the two separate observation checks, then demand one menu index. */
#define main separate_checks
#include "_trianglebank.c"
#undef main

static int traffic[M + 1], failures;
static int mode[M], words[M][2][S];

static void joint(Walk *w, int h) {
  if (h == 1) {
    traffic[0]++;
    return;
  }
  int based[h], cyclic[h];
  Byte x[h][S];
  for (int i = 0; i < h; i++) {
    based[i] = cyclic[i] = i;
    memcpy(x[i], w[i].word, length);
    cycle(x[i], length);
    for (int j = 0; j < i; j++)
      if (!memcmp(x[i], x[j], length)) {
        cyclic[i] = cyclic[j];
        break;
      }
  }
  Readout r[h];
  for (int i = 0; i < size[0]; i++) {
    int ok0 = separates(w, h, based, 0, i, r);
    int ok1 = separates(w, h, cyclic, 1, i, r);
    if (ok0 && ok1) {
      traffic[i] += h;
      return;
    }
    if (!failures) {
      /* The most recent failing comparison set duo. */
      mode[i] = !ok1;
      for (int j = 0; j < 2; j++)
        for (int s = 0; s < length; s++)
          words[i][j][s] = w[duo[j]].word[s];
    }
  }
  traffic[size[0]] += h;
  failures++;
}

int main(void) {
  if (separate_checks())
    return 1;
  assert(size[0] == size[1]);
  for (int i = 0; i < size[0]; i++)
    for (int j = 0; j < m; j++)
      assert(includes[0][i][j] == includes[1][i][j]);
  for (int i = 0; i < total;) {
    int j = i + 1;
    while (j < total && !memcmp(walk[i].edges, walk[j].edges, length))
      j++;
    joint(walk + i, j - i);
    i = j;
  }
  puts("joint");
  printf("%d", failures);
  for (int i = 0; i <= size[0]; i++)
    printf(" %d", traffic[i]);
  puts("");
  if (failures) {
    for (int i = 0; i < size[0]; i++) {
      printf("%d", mode[i]);
      for (int j = 0; j < 2; j++)
        for (int s = 0; s < length; s++)
          printf(" %d", words[i][j][s]);
      puts("");
    }
  }
  return 0;
}
