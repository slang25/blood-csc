#nullable enable
using System; using System.Collections.Generic; using System.Threading.Tasks;
class A {
  static Task<string> F() => null!;
  async Task<string> G() { return await F().ConfigureAwait(false); }
}
