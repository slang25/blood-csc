/// <summary>nowhere</summary>
using System;
using System.Collections.Generic;
using Text = System.Text.StringBuilder;

/** <summary>On a namespace</summary> */
namespace Docs.Inner
{
    /// <summary>A class. See <see cref="Two{T}"/>, <see cref="List{T}.Add(T)"/>, <see cref="Dictionary{TKey, TValue}.TryGetValue(TKey, out TValue)"/>,
    /// <see cref="Text"/>, <see cref="Docs"/>, <see cref="Docs.Inner"/>, <see cref="System.Collections.Generic"/>, <see cref="string"/>, <see cref="string.Length"/>.</summary>
    /// <remarks>Also <see cref="int.Parse(string)"/>; <see cref="global::System.Int32.MaxValue"/>; <see cref="T:Any.Thing"/>; <seealso cref='One.M(int)'/>; a &amp; b &lt;c&gt; &#65;</remarks>
    public class One : IDisposable
    {
        ///<summary>No space after the slashes, <see cref="M()"/>, <see cref="M(int)"/></summary>
        public const int A = 1, B = 2;

        /// <summary>
        /// Two fields: <see cref="A"/>
        ///   with a deeper line
        ///
        /// and an empty one, <see cref="E"/>, <see cref="this[int]"/>, <see cref="this[string, int]"/>, <see cref="P"/>.
        /// </summary>
        public int F, G;

        /// <summary>E</summary>
        public event EventHandler E, E2;

        /// <summary>Own</summary>
        /// <value>v</value>
        public event Action<string> Own { add { } remove { } }

        /// <summary>P</summary>
        public int P { get; set; }

        /// <summary>i</summary>
        /// <param name="i">one</param>
        public int this[int i] => i;
        /// <summary>s</summary>
        /// <param name="s">one</param><param name="i">two</param>
        /// <param name="value">what</param>
        public int this[string s, int i] { get => i; set { } }

        /// <summary>Made</summary>
        public One() { }
        /// <summary>Made of <paramref name="p"/></summary>
        /// <param name="p">p</param>
        /// <param name="q">q</param>
        public unsafe One(int* p, ref int q) { }
        /// <summary>static</summary>
        static One() { }
        /// <summary>gone</summary>
        ~One() { }

        /// <summary>M</summary>
        public void M() { }
        /// <summary>M <see cref="M{T}(T[], List{T})"/> and <see cref="M{T}(T[][,], T)" /></summary>
        /// <exception cref="ArgumentNullException">if so</exception>
        public void M(int a) { }
        /// <summary>M</summary>
        /// <typeparam name="T">t</typeparam>
        public void M<T>(T[] a, List<T> b) { }
        /// <summary>M <typeparamref name="T"/></summary>
        /// <typeparam
        ///     name="T"
        /// >t</typeparam>
        public void M<T>(T[][,] a, T b) { }
        // a comment between
        /// <summary>N</summary>
        // another
        [Obsolete]
        public (int a, string b) N((int a, string b) x, dynamic y, int? z, nint w, in DateTime d, out Nested.Deep e) { e = default; return x; }

        /// <summary>nested <see cref="Nested.Deep"/> <see cref="Deep"/>?</summary>
        public class Nested
        {
            /// <summary>deep, <see cref="M(int)"/>, <see cref="Nested"/></summary>
            public struct Deep { /** <summary>x</summary> */ public int X; }
        }

        /// <summary>+ <see cref="operator +"/> <see cref="operator -(One)"/> <see cref="operator &lt;(One, One)"/></summary>
        public static One operator +(One a, One b) => a;
        /// <summary>-</summary>
        public static One operator -(One a) => a;
        /// <summary>&lt;</summary>
        public static bool operator <(One a, One b) => false;
        /// <summary>&gt;</summary>
        public static bool operator >(One a, One b) => false;
        /// <summary>to <see cref="implicit operator int(One)"/> <see cref="explicit operator One(int)"/></summary>
        public static implicit operator int(One a) => 0;
        /// <summary>from</summary>
        public static explicit operator One(int a) => null;

        /// <summary>explicit, <see cref="IDisposable.Dispose"/></summary>
        void IDisposable.Dispose() { }

        /** <summary>
         *  starred
         *    more
         *  </summary>
         */
        public void Stars() { }
        /** one line <c>x</c> */
        public void Line() { }
        /**
            no stars <![CDATA[ a < b && c ]]> <!-- a note -->
              more
        */
        public void Bare() { }
        /** <summary>first
           uneven
         </summary> */
        public void Odd() { }
        #region R
        /// <summary>in a region</summary>
        #endregion
        public void Region() { }

        /// <summary>first</summary>

        /// <remarks>after a gap</remarks>
        public void Gap() { }
    }

    /// <summary>Two <typeparamref name="T"/> <see cref="Two{T}.Three{U}.M(T, U)"/> <see cref="Two{X}.Two(X)"/>?</summary>
    /// <typeparam name="T">t</typeparam>
    public class Two<T>
    {
        /// <summary>made <see cref="Two(T)"/></summary>
        public Two(T x) { }
        /// <summary>three</summary>
        /// <typeparam name="U">u</typeparam>
        public class Three<U>
        {
            /// <summary>m <typeparamref name="T"/></summary>
            public void M(T a, U b) { }
            /// <summary>n</summary>
            public Two<int>.Three<U> N(Two<T>.Three<U[]>[] a, IEnumerable<KeyValuePair<T, U>> b) => null;
        }
    }

    /// <summary>An enum <see cref="Kind.B"/></summary>
    public enum Kind
    {
        /// <summary>a</summary>
        A,
        /// <summary>b</summary>
        B = 5,
    }

    /// <summary>A delegate</summary>
    /// <param name="x">x</param>
    /// <typeparam name="T">t</typeparam>
    /// <returns><typeparamref name="T"/></returns>
    public delegate T Handler<T>(T x, params object[] rest);

    /// <summary>A record</summary>
    /// <param name="X">the x <see cref="Y"/></param>
    /// <param name="Y">
    /// the y
    /// </param>
    public record Person(int X, string Y)
    {
        /// <summary>more</summary>
        public int Z { get; init; }
    }

    /// <summary>primary <paramref name="a"/></summary>
    /// <param name="a">a</param>
    public class Primary(int a)
    {
        /// <summary>last</summary>
        public int Last => a;
    }

    /// <summary>one half</summary>
    public partial class Halves
    {
        /// <summary>declared</summary>
        partial void Later(int a);
        /// <summary>only declared</summary>
        public partial int Now(int a);
        /// <summary>never made</summary>
        partial void Never();
    }

    /// <summary>extensions <see cref="Add(int, int)"/></summary>
    public static class More
    {
        /// <summary>x <see cref="Halves"/></summary>
        public static int Add(this int a, int b = 3) => a;
        /// <summary>y</summary>
        public static unsafe void Call(delegate*<int, void> f, __arglist) { }
    }
}

/// <summary>global</summary>
public interface IGlobal
{
    /// <summary>in</summary>
    int this[params int[] x] { get; }
    /// <summary>body <see cref="Docs.Inner.One.M(int)"/></summary>
    void Body() { }
}

namespace Docs.Inner
{
    /// <remarks>the other half</remarks>
    public partial class Halves
    {
        partial void Later(int b) { }
        /// <summary>made</summary>
        public partial int Now(int a) => a;
    }
}
