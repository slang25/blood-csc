using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;

public class M
{
    int _n; string _s = "";
    Task<int> F(int x) => Task.FromResult(x);
    Task G() => Task.CompletedTask;

    public async Task B1() { try { Console.WriteLine(); } finally { await G(); } }
    public async Task<int> B2() { try { return await F(1); } finally { await G(); } }
    public async Task B3() { try { await G(); } catch (Exception e) { await F(1); Console.WriteLine(e); } }
    public async Task B4() { try { await G(); } catch { await F(1); } }
    public async Task B5() { try { await G(); } catch (InvalidOperationException) { await F(1); throw; } catch (Exception e) when (e.Message == _s) { await F(2); Console.WriteLine(e.Message); } catch (Exception) { Console.WriteLine("x"); } }
    public async Task<int> B6(int x) { for (int i = 0; i < x; i++) { try { if (i == 3) break; if (i == 4) continue; if (i == 5) return i; await F(i); } finally { await G(); } } return 0; }
    public async Task<int> B7() { try { try { return 1; } finally { await F(1); } } finally { await F(2); } }
    public async Task B8() { try { try { return; } catch (Exception e) { await F(1); Console.WriteLine(e); } } finally { await F(2); } }
    public async Task B9() { try { Console.WriteLine(1); } catch (Exception e) { try { await F(1); } catch (Exception f) { await F(2); Console.WriteLine(e.Message + f.Message); throw; } throw; } }
    public async Task B10() { try { Console.WriteLine(1); } catch (Exception e) { try { Console.WriteLine(e); } catch { throw; } finally { Console.WriteLine(); } await G(); } }
    public async Task B11<E>() where E : Exception { try { Console.WriteLine(1); } catch (E e) { await G(); Console.WriteLine(e); } }
    public async Task B12<E>() where E : Exception { try { Console.WriteLine(1); } catch (E e) when (e.Message != null) { await G(); Console.WriteLine(e); } }
    public async Task B13() { try { Console.WriteLine(1); } catch (Exception e) when (e is OperationCanceledException) { await G(); Console.WriteLine(e); } catch (Exception e) when (e.InnerException is { } i) { await G(); Console.WriteLine(i); } finally { Console.WriteLine(); } }
    public async Task B14() { try { Console.WriteLine(1); } catch (Exception e) { await G(); Console.WriteLine(e); } finally { await G(); } }
    public async Task B15() { foreach (var x in new List<int>()) { try { await F(x); } catch (Exception e) { await F(2); Action a = () => Console.WriteLine(e.Message + x); a(); } } }
    public async Task<string> B16() { string r; try { r = "a"; await G(); } catch (Exception) { r = "b"; await G(); } finally { _n++; } return r; }
    public async Task B17() { try { Console.WriteLine(1); } catch (Exception e) { throw new Exception("a", e); } finally { try { await G(); } finally { Console.WriteLine(2); } } }
    public async Task B18() { try { goto done; } finally { await G(); } done: Console.WriteLine(); }
    public async Task B19() { try { switch (_n) { case 1: return; case 2: Console.WriteLine(); break; default: throw new Exception(); } } finally { await G(); } Console.WriteLine(3); }
    public async Task B20(bool b) { try { while (b) { if (_n > 1) { break; } } } catch (Exception) when (b) { await G(); } }

    // lambdas and local functions
    public void L1() { Func<Task> f = async () => await G(); Func<Task<int>> g = async () => await F(1); Func<int, Task<int>> h = async x => { await G(); return x + _n; }; }
    public void L2(int q) { Func<Task> f = async () => { await F(q); q++; await F(q); }; f(); }
    public static void L3() { Func<Task> f = static async () => await Task.Delay(1); f(); }
    public async Task L4(int q) { async Task<int> Loc(int a) { await Task.Yield(); return a + q; } q += await Loc(2); await Run(async () => { await Loc(3); }); }
    static async Task Run(Func<Task> f) => await f();
    static Task<T> Run2<T>(Func<Task<T>> f) => f();
    static Task<T> Run2<T>(Func<T> f) => null!;
    public async Task L5() { var r = await Run2(async () => { await G(); return "s"; }); Console.WriteLine(r); var t = await Task.Run(async () => await F(3)); Console.WriteLine(t); await Task.Run(async () => { await G(); }); }
    public async Task<List<T>> L6<T>(IEnumerable<T> s, Func<T, Task<bool>> p) { var l = new List<T>(); foreach (var x in s) { if (await p(x)) l.Add(x); } return l; }
    public void L7() { Action a = async () => { await G(); }; a(); ThreadPool.QueueUserWorkItem(async _ => await G()); }
    public async Task L8() { var x = await F(1); Func<int> f = () => x; await G(); Console.WriteLine(f()); }
    public async Task L9() { for (int i = 0; i < 3; i++) { int k = i; Action a = () => k++; await F(k); a(); } }
    public static async Task<int> L10(int a) { static async Task<int> In(int b) => await Task.FromResult(b); return await In(a) + await In(a + 1); }
}
