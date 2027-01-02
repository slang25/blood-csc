using System;

static int One() => 1;
static int Two() => 2;

var given = args;
int Count() => given.Length + Two();
try { return Count() - One() - 1; } finally { Console.WriteLine(One()); }
