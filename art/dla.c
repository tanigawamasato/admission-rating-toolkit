/* Radial diffusion-limited aggregation from one point: the geometry of a Lichtenberg figure.
   Output: one line per particle "x y parent" (parent = index of the particle it stuck to, -1 for the seed).
   Usage: dla SIZE N seed > tree.txt */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static unsigned long long s;
static inline unsigned r32(void){ s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (unsigned)(s >> 11); }
static inline double u01(void){ return r32() / 4294967296.0; }
int main(int argc, char **argv){
    int S = atoi(argv[1]), N = atoi(argv[2]); s = 88172645463325252ULL ^ ((unsigned long long)atoi(argv[3]) * 2654435761ULL);
    int *g = malloc(sizeof(int) * S * S); for (int i = 0; i < S * S; i++) g[i] = -1;
    int *px = malloc(sizeof(int) * N), *py = malloc(sizeof(int) * N), *pp = malloc(sizeof(int) * N);
    int c = S / 2, n = 0; double R = 2;
    px[0] = c; py[0] = c; pp[0] = -1; g[c * S + c] = 0; n = 1;
    int dx[8] = {1,-1,0,0,1,1,-1,-1}, dy[8] = {0,0,1,-1,1,-1,1,-1};
    while (n < N && R < S / 2 - 8){
        double a = u01() * 6.283185307179586;
        int x = c + (int)((R + 4) * cos(a)), y = c + (int)((R + 4) * sin(a));
        for (;;){
            double ddx = x - c, ddy = y - c, rr = sqrt(ddx * ddx + ddy * ddy);
            if (rr > 2 * R + 30 || x < 1 || y < 1 || x >= S - 1 || y >= S - 1) break;
            /* big jumps when far from the cluster */
            if (rr > R + 12){ double j = rr - R - 8; double b = u01() * 6.283185307179586; x += (int)(j * cos(b)); y += (int)(j * sin(b)); continue; }
            int hit = -1;
            for (int k = 0; k < 8 && hit < 0; k++){ int q = g[(y + dy[k]) * S + x + dx[k]]; if (q >= 0) hit = q; }
            if (hit >= 0 && g[y * S + x] < 0){
                px[n] = x; py[n] = y; pp[n] = hit; g[y * S + x] = n; n++;
                if (rr > R) R = rr;
                break;
            }
            int d = r32() & 3; x += dx[d]; y += dy[d];
        }
    }
    for (int i = 0; i < n; i++) printf("%d %d %d\n", px[i], py[i], pp[i]);
    fprintf(stderr, "particles %d, radius %.0f\n", n, R);
    return 0;
}
