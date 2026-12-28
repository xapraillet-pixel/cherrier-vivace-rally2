# Cherrier Vivace Rally2 installer. Rebuilds the parts adapted from the game out of YOUR copy of BeamNG.drive, then installs the mod.
# Reads the game folder, never changes it.   Options: -Game <game folder>  -Target <folder to build in, instead of the mods folder>
param([string]$Game = '', [string]$Target = '')
$ErrorActionPreference = 'Stop'; $built = $null; $here = Split-Path -Parent $MyInvocation.MyCommand.Path; $root = Split-Path -Parent $here
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
Add-Type -ReferencedAssemblies System.IO.Compression, System.IO.Compression.FileSystem, System.Core -TypeDefinition @'
using System; using System.IO; using System.IO.Compression; using System.Text; using System.Text.RegularExpressions; using System.Collections.Generic; using System.Globalization; using System.Security.Cryptography;
public static class Rebuild {
    static readonly CultureInfo CI = CultureInfo.InvariantCulture; static readonly UTF8Encoding U8 = new UTF8Encoding(false);
    static readonly Regex Tok = new Regex("//[^\\n]*|/\\*.*?\\*/|\"(?:\\\\.|[^\"\\\\])*\"|[\\[\\]{}:]|[^\\s,\\[\\]{}:\"/]+|/", RegexOptions.Singleline);
    static readonly Regex Arr = new Regex("<float_array[^>]*>([^<]*)</float_array>\\s*<technique_common>\\s*<accessor[^>]*stride=\"(\\d)\"");
    static List<string> Tokens(string t) { var l = new List<string>(); foreach (Match m in Tok.Matches(t)) { string v = m.Value; if (!v.StartsWith("//") && !v.StartsWith("/*")) l.Add(v); } return l; }
    static string Text(byte[] b) { return U8.GetString(b); }
    static string Join(List<string> t) {
        var s = new StringBuilder(); string p = "";
        foreach (string x in t) { bool open = p == "" || p == "[" || p == "{" || p == ":"; if (!open && x != "]" && x != "}" && x != ":") s.Append(p == "]" || p == "}" ? ",\n" : ", "); s.Append(x); p = x; }
        return s.Append("\n").ToString();
    }
    public static int Run(string gameDir, string recipeDir, string outDir) {
        var src = new List<byte[]>(); var tok = new Dictionary<int, List<string>>(); var zips = new Dictionary<string, ZipArchive>(); var P2 = new List<double>(); var P3 = new List<double>(); int made = 0;
        string jf = null; List<string> cur = null; string mf = null; string tpl = null; List<string> arrays = null;
        Action flush = delegate {
            if (jf != null) { Write(outDir, jf, U8.GetBytes(Join(cur))); made++; jf = null; }
            if (mf != null) { var a = arrays; string r = Regex.Replace(tpl, "@@(\\d+)@@", delegate(Match m) { return a[int.Parse(m.Groups[1].Value)]; }); Write(outDir, mf, U8.GetBytes(r)); made++; mf = null; }
        };
        try {
            foreach (string line in File.ReadLines(Path.Combine(recipeDir, "recipe.txt"), U8)) {
                string[] c = line.Split('\t');
                switch (c[0]) {
                    case "S": {
                        ZipArchive z; if (!zips.TryGetValue(c[1], out z)) { z = ZipFile.OpenRead(Path.Combine(gameDir, "content", "vehicles", c[1])); zips[c[1]] = z; }
                        var e = z.GetEntry(c[2]); if (e == null) throw new Exception("GAMEVERSION " + c[2]); var ms = new MemoryStream(); using (var st = e.Open()) st.CopyTo(ms); byte[] b = ms.ToArray();
                        string h; using (var sha = SHA1.Create()) h = BitConverter.ToString(sha.ComputeHash(b)).Replace("-", "").ToLowerInvariant(); if (h != c[3]) throw new Exception("GAMEVERSION " + c[2]); src.Add(b); break; }
                    case "J": flush(); jf = c[1]; cur = new List<string>(); break;
                    case "L": cur.AddRange(line.Substring(2).Split('\x1f')); break;
                    case "C": { int i = int.Parse(c[1]); List<string> t; if (!tok.TryGetValue(i, out t)) { t = Tokens(Text(src[i])); tok[i] = t; } cur.AddRange(t.GetRange(int.Parse(c[2]), int.Parse(c[3]))); break; }
                    case "D": flush(); foreach (Match m in Arr.Matches(Text(src[int.Parse(c[1])]))) { string k = m.Groups[2].Value; if (k != "2" && k != "3") continue; var pool = k == "2" ? P2 : P3; foreach (string v in m.Groups[1].Value.Split((char[])null, StringSplitOptions.RemoveEmptyEntries)) pool.Add(double.Parse(v, CI)); } break;
                    case "M": flush(); mf = c[1]; tpl = File.ReadAllText(Path.Combine(recipeDir, c[2]), U8); arrays = new List<string>(); break;
                    case "A": {
                        int k = int.Parse(c[1]); var pool = k == 2 ? P2 : P3; var s = new StringBuilder();
                        foreach (string v in c[2].Split(' ')) {
                            string[] q; if (v[0] == 'r' || v[0] == 'm') { string[] w = v.Substring(1).Split(','); int i = int.Parse(w[0]); q = new string[k]; for (int d = 0; d < k; d++) q[d] = Math.Round(pool[i*k + d]*(v[0] == 'm' && d == 0 ? -1 : 1) + int.Parse(w[d + 1])/1e5, 5).ToString("0.#####", CI); } else q = v.Split(',');
                            foreach (string x in q) { if (s.Length > 0) s.Append(' '); s.Append(x); }
                        }
                        arrays.Add(s.ToString()); break; }
                    case "B": flush(); Write(outDir, c[2], src[int.Parse(c[1])]); made++; break;
                }
            }
            flush(); return made;
        } finally { foreach (var z in zips.Values) z.Dispose(); }
    }
    static void Write(string dir, string rel, byte[] b) { string p = Path.Combine(dir, rel.Replace('/', '\\')); Directory.CreateDirectory(Path.GetDirectoryName(p)); File.WriteAllBytes(p, b); }
}
'@
function Test-Game($p) { $p -and [IO.File]::Exists([IO.Path]::Combine($p, 'content\vehicles\vivace.zip')) }
function Find-Game {
    $l = @(); foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam') { $v = Get-ItemProperty $k -ErrorAction SilentlyContinue; if ($v) { $l += $v.SteamPath; $l += $v.InstallPath } }
    $l = @($l | Where-Object { $_ }); foreach ($s in @($l)) { $f = [IO.Path]::Combine($s, 'steamapps\libraryfolders.vdf'); if ([IO.File]::Exists($f)) { foreach ($m in [regex]::Matches([IO.File]::ReadAllText($f), '"path"\s+"([^"]+)"')) { $l += $m.Groups[1].Value.Replace('\\', '\') } } }
    $c = @($l | ForEach-Object { [IO.Path]::Combine($_, 'steamapps\common\BeamNG.drive') }); foreach ($d in [IO.DriveInfo]::GetDrives()) { if ($d.DriveType -eq 'Fixed' -and $d.IsReady) { foreach ($s in 'BeamNG.drive', 'Games\BeamNG.drive', 'SteamLibrary\steamapps\common\BeamNG.drive', 'Program Files (x86)\Steam\steamapps\common\BeamNG.drive', 'Program Files\Epic Games\BeamNG.drive') { $c += $d.Name + $s } } }
    foreach ($p in $c) { if (Test-Game $p) { return $p } }
}
try {
    Write-Host 'Cherrier Vivace Rally2 - installer'; Write-Host ''
    if (-not $Target -and (Get-Process 'BeamNG.drive*' -ErrorAction SilentlyContinue)) { throw 'BeamNG.drive is running. Close it, then start this installer again.' }
    if (-not $Game) { $Game = Find-Game }; if (-not (Test-Game $Game)) { $Game = (Read-Host 'Game not found. Paste the path of your BeamNG.drive folder').Trim('"', ' ') }; if (-not (Test-Game $Game)) { throw 'This folder does not contain BeamNG.drive.' }
    Write-Host "Game found: $Game"
    if ($Target) { $dest = $Target } else { $user = Join-Path $env:LOCALAPPDATA 'BeamNG\BeamNG.drive\current'; if (-not (Test-Path -LiteralPath $user)) { $user = (Read-Host 'BeamNG user folder not found. Start the game once, or paste its path').Trim('"', ' '); if (-not (Test-Path -LiteralPath $user)) { throw 'User folder not found.' } }; $dest = Join-Path $user 'mods\unpacked\cherrier_rally2' }
    $tmp = "$dest.new"; if (-not $Target) { $tmp = Join-Path $user ('cherrier_rally2_build_' + (Get-Date -Format yyyyMMdd_HHmmss)) }; if (Test-Path -LiteralPath $tmp) { throw "Folder already there: $tmp" }
    Write-Host 'Building the car from your game files, about a minute...'; New-Item -ItemType Directory -Force $tmp | Out-Null; $built = $tmp; Copy-Item (Join-Path $root 'mod\*') $tmp -Recurse
    $n = [Rebuild]::Run($Game, $here, $tmp); Write-Host "$n files rebuilt."
    if (Test-Path -LiteralPath $dest) { if ($Target) { throw "Folder already there: $dest" }; $old = Join-Path $user ('cherrier_rally2_old_' + (Get-Date -Format yyyyMMdd_HHmmss)); Move-Item -LiteralPath $dest $old; Write-Host "Previous version kept in: $old" }
    $up = Split-Path -Parent $dest; if (-not (Test-Path -LiteralPath $up)) { New-Item -ItemType Directory -Force $up | Out-Null }; Move-Item -LiteralPath $tmp $dest
    Write-Host ''; Write-Host "Done. Installed in: $dest" -ForegroundColor Green; Write-Host 'Start BeamNG.drive, then Vehicles > Cherrier Vivace > Rally2.'; exit 0
} catch {
    $m = $_.Exception.Message; if ($built -and (Test-Path -LiteralPath $built)) { Remove-Item -LiteralPath $built -Recurse -Force -ErrorAction SilentlyContinue }; Write-Host ''; if ($m -match 'GAMEVERSION (.+?)"?$') { $m = 'Your version of BeamNG.drive does not match this release of the car (' + $Matches[1] + '). Update the game, or wait for a new release here.' }
    Write-Host "Not installed. $m" -ForegroundColor Red; exit 1
}
