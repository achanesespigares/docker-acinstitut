#include <stdio.h>

int main(void) {
    double notas[] = {7, 8}, suma = 0;
    for (int i = 0; i < 2; i++) suma += notas[i];
    printf("%.1f\n", suma / 2);
}
