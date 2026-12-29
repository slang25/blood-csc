#nullable enable
using System; using System.Collections.Generic; using System.Threading.Tasks;
class A {
  abstract class S { public virtual Task<string> G() => null!; }
  class T : S { public override async Task<string> G() { return await F().ConfigureAwait(false); } }
  static Task<string> F() => null!;
}
