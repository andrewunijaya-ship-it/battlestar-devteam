#Requires -Version 5.1
<#
  Code-language gate: flag Han characters and full-width CJK punctuation in CODE.

  Rule (config/team-rules.md, "Code language"): source code, comments, identifiers, commit
  messages, log lines and PR text are English - frontend and backend alike. Chinese is allowed
  only where the development requirement needs it (i18n resources, Chinese-only product copy,
  Chinese business data the feature must carry) and must be confined to those files.

  This gate is deliberately file-scoped, not line-scoped: the exceptions are i18n/locale/
  translation files, never "one Chinese comment in an English file".

  Usage:
    pwsh ./scripts/check-code-language.ps1                     # scan this repo's own code
    pwsh ./scripts/check-code-language.ps1 -Path C:/Users/Admin/work/mylrmp2   # a project clone
    pwsh ./scripts/check-code-language.ps1 -Path ... -FailOnFind               # CI / role gate
    pwsh ./scripts/check-code-language.ps1 -Path ... -Json | ConvertFrom-Json  # machine-readable
    pwsh ./scripts/check-code-language.ps1 -Path ... -IncludeDocs              # also scan *.md

  Exit codes: 0 = clean (or findings without -FailOnFind), 1 = findings with -FailOnFind,
              2 = bad path.
#>
[CmdletBinding()]
param(
    [string]$Path = "",
    [switch]$IncludeDocs,
    [switch]$FailOnFind,
    [switch]$Json,
    [int]$MaxFileKb = 2048
)

$ErrorActionPreference = "Stop"
if (-not $Path) { $Path = Split-Path -Parent (Split-Path -Parent $PSCommandPath) }
if (-not (Test-Path -LiteralPath $Path)) { Write-Error "path not found: $Path"; exit 2 }
$root = (Resolve-Path -LiteralPath $Path).Path

# --- what counts as code ----------------------------------------------------
$include = @(
    "*.php", "*.phtml", "*.ts", "*.tsx", "*.js", "*.jsx", "*.mjs", "*.cjs",
    "*.vue", "*.svelte", "*.css", "*.scss", "*.sass", "*.less",
    "*.py", "*.ps1", "*.psm1", "*.sh", "*.bash",
    "*.go", "*.rs", "*.java", "*.kt", "*.cs", "*.rb", "*.ex", "*.exs",
    "*.sql", "*.graphql", "*.proto", "*.tf", "*.dockerfile", "Dockerfile",
    "*.blade.php", "*.twig", "*.erb", "*.hbs", "*.ejs", "*.astro"
)
if ($IncludeDocs) { $include += @("*.md", "*.txt", "*.yml", "*.yaml", "*.json") }

# --- directories never scanned ---------------------------------------------
$skipDirs = @(
    ".git", "node_modules", "vendor", "dist", "build", "out", "coverage",
    "log", "logs", ".launch", "storage", "cache", ".cache", "tmp", "temp",
    "public/build", "public/hot", ".idea", ".vscode", "Pods", ".nuxt", ".output",
    "bower_components", "target", "bin", "obj", "__pycache__", ".venv", "venv"
)

# --- paths that are legitimately Chinese (development requirement) ----------
$allowPaths = @(
    "i18n", "locales", "locale", "lang", "languages", "translations", "messages",
    "lang/*", "resources/lang", "src/locales", "src/i18n",
    "08-trans-ms", "09-trans-en", "10-trans-zh",
    "*.zh.md", "*.ms.md", "*.zh-CN.*", "*.zh_CN.*", "zh-CN", "zh_CN", "zh-TW", "zh_TW",
    "*.min.js", "*.min.css", "*.map"
)

# --- the CJK pattern --------------------------------------------------------
# Han ideographs (all planes used in practice) + CJK punctuation + full-width forms.
# Hangul/Kana are not included: this team's rule is about Chinese.
$cjk = '[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF\u3000-\u303F\uFF01-\uFF60]'

function Test-AllowPath([string]$relative) {
    $norm = $relative -replace '\\', '/'
    foreach ($a in $allowPaths) {
        if ($norm -like $a) { return $true }
        if ($norm -like "*/$a" -or $norm -like "*/$a/*" -or $norm -like "$a/*") { return $true }
        if ($norm -match ('(^|/)' + [regex]::Escape($a) + '(/|$)')) { return $true }
    }
    return $false
}

$files = @()
foreach ($pattern in ($include | Sort-Object -Unique)) {
    $found = Get-ChildItem -LiteralPath $root -Filter $pattern -Recurse -File -ErrorAction SilentlyContinue
    foreach ($f in $found) { $files += $f }
}
$files = $files | Sort-Object FullName -Unique

$findings = @()
$scanned = 0
foreach ($f in $files) {
    $rel = $f.FullName.Substring($root.Length).TrimStart('\', '/')
    $relNorm = $rel -replace '\\', '/'
    $skip = $false
    foreach ($d in $skipDirs) {
        if ($relNorm -eq $d -or $relNorm.StartsWith($d + '/') -or $relNorm -like "*/$d/*") { $skip = $true; break }
    }
    if ($skip) { continue }
    if (Test-AllowPath $relNorm) { continue }
    if ($f.Length -gt ($MaxFileKb * 1024)) { continue }
    $scanned++

    $lineNo = 0
    foreach ($line in (Get-Content -LiteralPath $f.FullName -Encoding UTF8 -ErrorAction SilentlyContinue)) {
        $lineNo++
        if ($line -notmatch $cjk) { continue }
        # inline waiver, for the rare line that must carry the requirement's own Chinese
        if ($line -match 'i18n-allow|code-lang:\s*allow') { continue }
        $text = $line.Trim()
        if ($text.Length -gt 160) { $text = $text.Substring(0, 160) + "..." }
        $findings += [pscustomobject]@{ file = $relNorm; line = $lineNo; text = $text }
    }
}

$result = [pscustomobject]@{
    root      = $root
    scanned   = $scanned
    findings  = $findings.Count
    files     = @($findings | Group-Object file | ForEach-Object { [pscustomobject]@{ file = $_.Name; hits = $_.Count } })
    detail    = $findings
}

if ($Json) {
    $result | ConvertTo-Json -Depth 6
} else {
    Write-Host "code-language: root=$root scanned=$scanned findings=$($findings.Count)"
    if ($findings.Count -eq 0) {
        Write-Host "  clean - no Han characters in code outside the allowed i18n/translation paths"
    } else {
        foreach ($g in $result.files) { Write-Host ("  " + $g.file + "  (" + $g.hits + ")") }
        Write-Host ""
        foreach ($d in ($findings | Select-Object -First 40)) {
            Write-Host ("  {0}:{1}: {2}" -f $d.file, $d.line, $d.text)
        }
        if ($findings.Count -gt 40) { Write-Host ("  ... +" + ($findings.Count - 40) + " more") }
        Write-Host ""
        Write-Host "  Rule: code and comments are English (frontend and backend). Chinese belongs in"
        Write-Host "  i18n/locale/translation files, or a line the development requirement needs -"
        Write-Host "  mark such a line with an 'i18n-allow' comment and say why in the hand-off."
    }
}

if ($FailOnFind -and $findings.Count -gt 0) { exit 1 }
exit 0
