using System; using System.Collections.Generic; using System.Threading.Tasks;
/// What only unoptimised code shows: slots beyond the short forms, delegates and `null`, and names that lambdas share.
class A {
    Action? f; event Func<int, int>? E; static Action? S;
    bool D1() => f == null; bool D2() => f != null; bool D3() => E == null; bool D4(Action? a, Action? b) => a == b || a != null && null != b;
    void D5() { if (f == null) f = () => { }; if (S is null) S = D5; S?.Invoke(); f(); E?.Invoke(1); }
    int L1(int a) {
        int v0 = a + 0; int v1 = a + 1; int v2 = a + 2; int v3 = a + 3; int v4 = a + 4; int v5 = a + 5; int v6 = a + 6; int v7 = a + 7; int v8 = a + 8; int v9 = a + 9;
        int v10 = a + 10; int v11 = a + 11; int v12 = a + 12; int v13 = a + 13; int v14 = a + 14; int v15 = a + 15; int v16 = a + 16; int v17 = a + 17; int v18 = a + 18; int v19 = a + 19;
        int v20 = a + 20; int v21 = a + 21; int v22 = a + 22; int v23 = a + 23; int v24 = a + 24; int v25 = a + 25; int v26 = a + 26; int v27 = a + 27; int v28 = a + 28; int v29 = a + 29;
        int v30 = a + 30; int v31 = a + 31; int v32 = a + 32; int v33 = a + 33; int v34 = a + 34; int v35 = a + 35; int v36 = a + 36; int v37 = a + 37; int v38 = a + 38; int v39 = a + 39;
        int v40 = a + 40; int v41 = a + 41; int v42 = a + 42; int v43 = a + 43; int v44 = a + 44; int v45 = a + 45; int v46 = a + 46; int v47 = a + 47; int v48 = a + 48; int v49 = a + 49;
        int v50 = a + 50; int v51 = a + 51; int v52 = a + 52; int v53 = a + 53; int v54 = a + 54; int v55 = a + 55; int v56 = a + 56; int v57 = a + 57; int v58 = a + 58; int v59 = a + 59;
        int v60 = a + 60; int v61 = a + 61; int v62 = a + 62; int v63 = a + 63; int v64 = a + 64; int v65 = a + 65; int v66 = a + 66; int v67 = a + 67; int v68 = a + 68; int v69 = a + 69;
        int v70 = a + 70; int v71 = a + 71; int v72 = a + 72; int v73 = a + 73; int v74 = a + 74; int v75 = a + 75; int v76 = a + 76; int v77 = a + 77; int v78 = a + 78; int v79 = a + 79;
        int v80 = a + 80; int v81 = a + 81; int v82 = a + 82; int v83 = a + 83; int v84 = a + 84; int v85 = a + 85; int v86 = a + 86; int v87 = a + 87; int v88 = a + 88; int v89 = a + 89;
        int v90 = a + 90; int v91 = a + 91; int v92 = a + 92; int v93 = a + 93; int v94 = a + 94; int v95 = a + 95; int v96 = a + 96; int v97 = a + 97; int v98 = a + 98; int v99 = a + 99;
        int v100 = a + 100; int v101 = a + 101; int v102 = a + 102; int v103 = a + 103; int v104 = a + 104; int v105 = a + 105; int v106 = a + 106; int v107 = a + 107; int v108 = a + 108; int v109 = a + 109;
        int v110 = a + 110; int v111 = a + 111; int v112 = a + 112; int v113 = a + 113; int v114 = a + 114; int v115 = a + 115; int v116 = a + 116; int v117 = a + 117; int v118 = a + 118; int v119 = a + 119;
        int v120 = a + 120; int v121 = a + 121; int v122 = a + 122; int v123 = a + 123; int v124 = a + 124; int v125 = a + 125; int v126 = a + 126; int v127 = a + 127; int v128 = a + 128; int v129 = a + 129;
        int v130 = a + 130; int v131 = a + 131; int v132 = a + 132; int v133 = a + 133; int v134 = a + 134; int v135 = a + 135; int v136 = a + 136; int v137 = a + 137; int v138 = a + 138; int v139 = a + 139;
        int v140 = a + 140; int v141 = a + 141; int v142 = a + 142; int v143 = a + 143; int v144 = a + 144; int v145 = a + 145; int v146 = a + 146; int v147 = a + 147; int v148 = a + 148; int v149 = a + 149;
        int v150 = a + 150; int v151 = a + 151; int v152 = a + 152; int v153 = a + 153; int v154 = a + 154; int v155 = a + 155; int v156 = a + 156; int v157 = a + 157; int v158 = a + 158; int v159 = a + 159;
        int v160 = a + 160; int v161 = a + 161; int v162 = a + 162; int v163 = a + 163; int v164 = a + 164; int v165 = a + 165; int v166 = a + 166; int v167 = a + 167; int v168 = a + 168; int v169 = a + 169;
        int v170 = a + 170; int v171 = a + 171; int v172 = a + 172; int v173 = a + 173; int v174 = a + 174; int v175 = a + 175; int v176 = a + 176; int v177 = a + 177; int v178 = a + 178; int v179 = a + 179;
        int v180 = a + 180; int v181 = a + 181; int v182 = a + 182; int v183 = a + 183; int v184 = a + 184; int v185 = a + 185; int v186 = a + 186; int v187 = a + 187; int v188 = a + 188; int v189 = a + 189;
        int v190 = a + 190; int v191 = a + 191; int v192 = a + 192; int v193 = a + 193; int v194 = a + 194; int v195 = a + 195; int v196 = a + 196; int v197 = a + 197; int v198 = a + 198; int v199 = a + 199;
        int v200 = a + 200; int v201 = a + 201; int v202 = a + 202; int v203 = a + 203; int v204 = a + 204; int v205 = a + 205; int v206 = a + 206; int v207 = a + 207; int v208 = a + 208; int v209 = a + 209;
        int v210 = a + 210; int v211 = a + 211; int v212 = a + 212; int v213 = a + 213; int v214 = a + 214; int v215 = a + 215; int v216 = a + 216; int v217 = a + 217; int v218 = a + 218; int v219 = a + 219;
        int v220 = a + 220; int v221 = a + 221; int v222 = a + 222; int v223 = a + 223; int v224 = a + 224; int v225 = a + 225; int v226 = a + 226; int v227 = a + 227; int v228 = a + 228; int v229 = a + 229;
        int v230 = a + 230; int v231 = a + 231; int v232 = a + 232; int v233 = a + 233; int v234 = a + 234; int v235 = a + 235; int v236 = a + 236; int v237 = a + 237; int v238 = a + 238; int v239 = a + 239;
        int v240 = a + 240; int v241 = a + 241; int v242 = a + 242; int v243 = a + 243; int v244 = a + 244; int v245 = a + 245; int v246 = a + 246; int v247 = a + 247; int v248 = a + 248; int v249 = a + 249;
        int v250 = a + 250; int v251 = a + 251; int v252 = a + 252; int v253 = a + 253; int v254 = a + 254; int v255 = a + 255; int v256 = a + 256; int v257 = a + 257; int v258 = a + 258; int v259 = a + 259;
        int v260 = a + 260; int v261 = a + 261; int v262 = a + 262; int v263 = a + 263; int v264 = a + 264; int v265 = a + 265; int v266 = a + 266; int v267 = a + 267; int v268 = a + 268; int v269 = a + 269;
        int v270 = a + 270; int v271 = a + 271; int v272 = a + 272; int v273 = a + 273; int v274 = a + 274; int v275 = a + 275; int v276 = a + 276; int v277 = a + 277; int v278 = a + 278; int v279 = a + 279;
        int v280 = a + 280; int v281 = a + 281; int v282 = a + 282; int v283 = a + 283; int v284 = a + 284; int v285 = a + 285; int v286 = a + 286; int v287 = a + 287; int v288 = a + 288; int v289 = a + 289;
        int v290 = a + 290; int v291 = a + 291; int v292 = a + 292; int v293 = a + 293; int v294 = a + 294; int v295 = a + 295; int v296 = a + 296; int v297 = a + 297; int v298 = a + 298; int v299 = a + 299;
        ref int r = ref v299; r = v3 + v254 + v255 + v256; v258++; L(ref v257); int k = v299; while (k > 0) { var t = k; k = t - 1; if (t == 7) break; }
        return v0 + v37 + v74 + v111 + v148 + v185 + v222 + v259 + v296;
        static void L(ref int x) { x = 4; }
    }
    async Task<int> L2(int a) {
        int s = 0;
        for (int i = 0; i < a; i++) { int p = i, q = p * 2; await Task.Yield(); s += p + q; Func<int> g = () => p + q + s; s = g(); }
        foreach (var x in new[] { 1, 2, 3 }) { try { s += await Task.FromResult(x); } catch (Exception e) when (e.Message is "a" or { Length: > 3 }) { await Task.Delay(s); throw; } finally { s--; } }
        return s;
    }
    IEnumerable<int> L3(int[] a) { lock (a) { foreach (var x in a) { if (x > 2) yield return x; else if (x < 0) yield break; } } using (var m = new System.IO.MemoryStream()) { yield return (int)m.Length; } }
}
class B {
    static object? T(out int x) { x = 1; return null; }
    B(object? a, int b, ref int c) { c++; }
    public B() : this(T(out var x), ((Func<int>)(() => x++))(), ref x) => Console.WriteLine(x);
    public B(int k) : this(T(out var x), ((Func<int>)(() => x++))(), ref x) { var y = x; Action a = () => y++; a(); }
}
class C(object? a, int b) : D(T(out var x), () => b) { static object? T(out int x) { x = 1; return null; } int P => b; }
class C2(object? a, int b) : D(T(out var x), () => x) { static object? T(out int x) { x = 1; return null; } }
class D(object? a, Func<int> f) { object? z = a; int w = f(); }
class F {
    object? P { get; set; } object? Q { get; set; } static object? M() => null; static int G(Func<int?> f) => 0; static int H(int a, int b) => a;
    static int S1() { return M() switch { 1 => M() switch { F { P: int p, Q: F { P: int q } } => G(() => p + q), _ => 10 }, 2 => M() switch { F { P: int r } => G(() => r), _ => 20 }, F { Q: int s } => G(() => s), _ => 0 } switch { var t when t > 0 => G(() => t), _ => 0 }; }
    static int S2(F f) => H(f.P is F { P: string } or 3 ? 1 : 2, f.Q switch { string v => f.P is F { Q: int or long } w && w.P is 1 or 2 ? G(() => v.Length) : 3, int x => H(x, M() switch { int y => G(() => y + x), _ => x }), _ => 4 });
}
