using System; using System.IO;
class NE : Exception {}
class C { static int G() => 1;
 void A(out int k) { try { k = G(); } catch (NE) { throw; } catch (Exception ex) { throw new IOException(ex.Message); } }
 void A2(out int k) { try { k = G(); } catch (Exception ex) { throw new IOException(ex.Message); } }
 void B() { try { G(); } catch (NE) { throw; } catch (Exception ex) { throw new IOException(ex.Message); } }
 void D() { try { G(); } catch (NE) { G(); } catch (Exception ex) { throw new IOException(ex.Message); } }
 void E() { try { G(); } catch (NE) { throw; } catch (Exception ex) { Console.WriteLine(ex.Message); } }
}
