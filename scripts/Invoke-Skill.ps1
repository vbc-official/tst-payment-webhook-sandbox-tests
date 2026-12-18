<#
.SYNOPSIS
PowerShell runner for standalone skill repository tst-payment-webhook-sandbox-tests.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/tst-payment-webhook-sandbox-tests'
)

$ErrorActionPreference = 'Stop'
$SkillId = '121'
$SkillSlug = 'tst-payment-webhook-sandbox-tests'
$RepoUrl = 'https://github.com/vbc-official/tst-payment-webhook-sandbox-tests.git'

$RequiredInputs = @(
    @{ Field = 'Payment Provider'; Detail = 'Stripe, PayPal, Adyen, VNPay, MoMo, or custom gateway.' },
    @{ Field = 'Flows in Scope'; Detail = 'One-time payment, subscription lifecycle, refund/dispute, or payout.' },
    @{ Field = 'Webhook Events'; Detail = 'Exact event types handled and local CLI/mock signature secret.' },
    @{ Field = 'Ledger/DB Model'; Detail = 'Order/payment/transaction tables and state-transition rules.' }
)
$Checklist = @(
    'Sandbox-only key/URL assertion in test setup.',
    'Tests for valid, invalid, and tampered webhook signatures.',
    'Duplicate and concurrent webhook idempotency tests.',
    'Coverage for declines, refunds, out-of-order events, and integer minor-unit math.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Testing Payment Flows, Refunds, and Webhook Edge Cases Safely'
            Category = 'Testing, Debugging & Quality'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
