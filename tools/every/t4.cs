#nullable enable
public interface IA<TA> where TA : ID<string> { }
public interface IE<TIE> : IA<TIE> where TIE : ID<string> {}
public interface IE2<TIE> : IA<TIE> where TIE : ID<string?> {}
public interface ID<T> {}
