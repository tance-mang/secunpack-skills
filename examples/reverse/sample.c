#include <stdio.h>
/* Harmless offline reverse-engineering exercise. No network or file changes. */
int add_demo(int a,int b){return a+b;}
int main(void){puts("SecUnpack fictional reverse sample");return add_demo(1,2)==3?0:1;}
