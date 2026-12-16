#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$handbook = Join-Path $root 'handbook'
$markdown = Get-Content (Join-Path $handbook 'handbook.md') -Raw
$body = (ConvertFrom-Markdown -InputObject $markdown).Html
# Explicit source anchors are shared with GitHub's Markdown view.
$body = [regex]::Replace($body, '<(h[1-6]) id="[^"]*"', '<$1')
$template = Get-Content (Join-Path $PSScriptRoot 'handbook-template.html') -Raw
if (-not $template.Contains('<!-- HANDBOOK -->')) {
    throw 'The handbook template content marker is missing.'
}
$html = $template.Replace('<!-- HANDBOOK -->', $body)
Set-Content (Join-Path $handbook 'index.html') -Value $html -Encoding utf8NoBOM -NoNewline
Write-Output 'Built handbook/index.html from handbook/handbook.md.'
