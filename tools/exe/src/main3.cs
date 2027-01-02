using System.Threading.Tasks;
namespace N
{
    public class Start<T> { static void Main() { } }
    public class Start
    {
        public static Task<int> Main(string[] arguments) => Task.FromResult(arguments.Length);
        public static int Main(int x) => x;
    }
}
