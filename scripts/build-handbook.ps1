#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$handbook = Join-Path $root 'handbook'
$template = Get-Content (Join-Path $PSScriptRoot 'handbook-template.html') -Raw
foreach ($marker in @('<!-- HANDBOOK -->', '<!-- NAVIGATION -->', '<!-- ASSET-PREFIX -->', '<!-- HANDBOOK-HOME -->')) {
    if (-not $template.Contains($marker)) { throw "Missing handbook template marker $marker." }
}
$landing = Get-Item (Join-Path $handbook 'README.md')
$chapters = @(Get-ChildItem (Join-Path $handbook 'chapters') -Filter '*.md' -File | Sort-Object Name)
if ($chapters.Count -ne 12) {
    throw "Expected 11 chapters and the unresolved-items appendix; found $($chapters.Count) files."
}
$landingMarkdown = Get-Content $landing.FullName -Raw
$tocPattern = '(?m)^(?<indent> *)- \[(?<label>[^\]]+)\]\(chapters/(?<file>[^#]+)\.md#(?<anchor>[^)]+)\)'
$entries = [regex]::Matches($landingMarkdown, $tocPattern)
$navigation = [System.Collections.Generic.List[object]]::new()
foreach ($entry in $entries) {
    $item = [pscustomobject]@{
        Label = $entry.Groups['label'].Value
        File = $entry.Groups['file'].Value
        Anchor = $entry.Groups['anchor'].Value
        Indent = $entry.Groups['indent'].Value.Length
    }
    if ($item.Indent -eq 0) {
        $navigation.Add([pscustomobject]@{ Chapter = $item; Sections = [System.Collections.Generic.List[object]]::new() })
    } elseif ($navigation.Count -gt 0 -and $item.File -eq $navigation[-1].Chapter.File) {
        $navigation[-1].Sections.Add($item)
    } else {
        throw "Invalid handbook contents entry: $($entry.Value)"
    }
}
if ($navigation.Count -ne $chapters.Count) {
    throw "Expected $($chapters.Count) chapter links in the Markdown contents; found $($navigation.Count)."
}
foreach ($chapter in $chapters) {
    if (@($navigation | Where-Object { $_.Chapter.File -eq $chapter.BaseName }).Count -ne 1) {
        throw "Missing or duplicate contents entry for $($chapter.Name)."
    }
}
foreach ($file in @($landing) + $chapters) {
    $markdown = Get-Content $file.FullName -Raw
    $body = (ConvertFrom-Markdown -InputObject $markdown).Html
    # Explicit source anchors are shared with GitHub's Markdown view.
    $body = [regex]::Replace($body, '<(h[1-6]) id="[^"]*"', '<$1')
    if ($file.FullName -eq $landing.FullName) {
        $body = [regex]::Replace($body, '(href="chapters/[^"#]+)\.md(?=[#"])', '$1.html')
        $target = Join-Path $handbook 'index.html'
        $title = 'Bolton Troop 1 Handbook - Revised Edition'
        $assetPrefix = ''
        $handbookHome = './'
        $chapterPrefix = 'chapters/'
        $homeCurrent = ' aria-current="page"'
    } else {
        $body = $body.Replace('href="../README.md"', 'href="../index.html"')
        $body = [regex]::Replace($body, '(href="(?:\d{2}-)[^"#]+)\.md(?=[#"])', '$1.html')
        $target = [System.IO.Path]::ChangeExtension($file.FullName, '.html')
        $titleMatch = [regex]::Match($markdown, '(?m)^# (.+)$')
        if (-not $titleMatch.Success) { throw "Missing chapter title in $($file.Name)." }
        $title = $titleMatch.Groups[1].Value.Trim() + ' - Bolton Troop 1 Handbook'
        $assetPrefix = '../'
        $handbookHome = '../index.html'
        $chapterPrefix = ''
        $homeCurrent = ''
    }
    $nav = [System.Text.StringBuilder]::new()
    [void]$nav.AppendLine("          <a class=`"home-link`" href=`"$handbookHome`"$homeCurrent>Handbook contents</a>")
    foreach ($group in $navigation) {
        $name = $group.Chapter.File
        $label = [System.Net.WebUtility]::HtmlEncode($group.Chapter.Label)
        $url = [System.Net.WebUtility]::HtmlEncode("$chapterPrefix$name.html")
        $isCurrent = $file.FullName -ne $landing.FullName -and $file.BaseName -eq $name
        $current = if ($isCurrent) { ' aria-current="page"' } else { '' }
        $open = if ($isCurrent) { ' open' } else { '' }
        [void]$nav.AppendLine("          <details class=`"chapter-menu`"$open>")
        [void]$nav.AppendLine("            <summary><a class=`"chapter-link`" href=`"$url`"$current>$label</a></summary>")
        [void]$nav.AppendLine('              <ul>')
        foreach ($section in $group.Sections) {
            $sectionLabel = [System.Net.WebUtility]::HtmlEncode($section.Label)
            $anchor = [System.Net.WebUtility]::HtmlEncode($section.Anchor)
            $class = if ($section.Indent -gt 2) { ' class="subsection"' } else { '' }
            [void]$nav.AppendLine("                <li$class><a class=`"section-link`" href=`"$url#$anchor`">$sectionLabel</a></li>")
        }
        [void]$nav.AppendLine('              </ul>')
        [void]$nav.AppendLine('          </details>')
    }
    $html = $template.Replace('<!-- HANDBOOK -->', $body).Replace(
        '<!-- NAVIGATION -->', $nav.ToString().TrimEnd()
    ).Replace(
        '<!-- ASSET-PREFIX -->', $assetPrefix
    ).Replace(
        '<!-- HANDBOOK-HOME -->', $handbookHome
    ).Replace(
        '<title>Bolton Troop 1 Handbook (September 2013)</title>',
        '<title>' + [System.Net.WebUtility]::HtmlEncode($title) + '</title>'
    )
    Set-Content $target -Value $html -Encoding utf8NoBOM -NoNewline
}
Write-Output "Built handbook contents and $($chapters.Count) chapter pages."
