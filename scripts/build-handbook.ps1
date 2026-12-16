#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$handbook = Join-Path $root 'handbook'
$template = Get-Content (Join-Path $PSScriptRoot 'handbook-template.html') -Raw
if (-not $template.Contains('<!-- HANDBOOK -->')) {
    throw 'The handbook template content marker is missing.'
}
$landing = Get-Item (Join-Path $handbook 'README.md')
$chapters = @(Get-ChildItem (Join-Path $handbook 'chapters') -Filter '*.md' -File | Sort-Object Name)
if ($chapters.Count -ne 12) {
    throw "Expected 12 chapter and survey Markdown files; found $($chapters.Count)."
}
foreach ($file in @($landing) + $chapters) {
    $markdown = Get-Content $file.FullName -Raw
    $body = (ConvertFrom-Markdown -InputObject $markdown).Html
    # Explicit source anchors are shared with GitHub's Markdown view.
    $body = [regex]::Replace($body, '<(h[1-6]) id="[^"]*"', '<$1')
    if ($file.FullName -eq $landing.FullName) {
        $body = [regex]::Replace($body, '(href="chapters/[^"#]+)\.md(?=[#"])', '$1.html')
        $target = Join-Path $handbook 'index.html'
        $title = 'Bolton Troop 1 Handbook (September 2013)'
    } else {
        $body = $body.Replace('href="../README.md"', 'href="../index.html"')
        $body = [regex]::Replace($body, '(href="(?:\d{2}-)[^"#]+)\.md(?=[#"])', '$1.html')
        $target = [System.IO.Path]::ChangeExtension($file.FullName, '.html')
        $titleMatch = [regex]::Match($markdown, '(?m)^# (.+)$')
        if (-not $titleMatch.Success) { throw "Missing chapter title in $($file.Name)." }
        $title = $titleMatch.Groups[1].Value.Trim() + ' - Bolton Troop 1 Handbook'
    }
    $html = $template.Replace('<!-- HANDBOOK -->', $body).Replace(
        '<title>Bolton Troop 1 Handbook (September 2013)</title>',
        '<title>' + [System.Net.WebUtility]::HtmlEncode($title) + '</title>'
    )
    Set-Content $target -Value $html -Encoding utf8NoBOM -NoNewline
}
Write-Output "Built handbook contents and $($chapters.Count) chapter pages."
