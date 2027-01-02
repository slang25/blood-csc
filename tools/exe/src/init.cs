using System;
using System.Runtime.CompilerServices;

Console.WriteLine("main");

static class First
{
    [ModuleInitializer]
    internal static void Init() => Console.WriteLine("first");

    internal static class Inner
    {
        [ModuleInitializer, Obsolete]
        public static void Init() => Console.WriteLine("inner");
    }
}

partial class Second
{
    [ModuleInitializer]
    internal static partial void Init();
    internal static partial void Init() => Console.WriteLine("second");
}

static class Many
{
    [ModuleInitializer] internal static void M13() { }
    [ModuleInitializer] internal static void M12() { }
    [ModuleInitializer] internal static void M11() { }
    [ModuleInitializer] internal static void M10() { }
    [ModuleInitializer] internal static void M09() { }
    [ModuleInitializer] internal static void M08() { }
    [ModuleInitializer] internal static void M07() { }
    [ModuleInitializer] internal static void M06() { }
    [ModuleInitializer] internal static void M05() { }
    [ModuleInitializer] internal static void M04() { }
    [ModuleInitializer] internal static void M03() { }
    [ModuleInitializer] internal static void M02() { }
    [ModuleInitializer] internal static void M01() { }
}
