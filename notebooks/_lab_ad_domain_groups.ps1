# ─────────────────────────────────────────────────────────────────────────────
# New-DomainGroups.ps1
# Creates predefined universal groups in Active Directory.
#
# Requirements:
#   - Run on a Domain Controller or machine with RSAT AD module installed
#   - Run as Domain Admin (or account with group-creation rights)
#
# Usage:
#   .\New-DomainGroups.ps1
#   .\New-DomainGroups.ps1 -WhatIf        # dry run, no changes made
#   .\New-DomainGroups.ps1 -Force         # overwrite existing groups
# ─────────────────────────────────────────────────────────────────────────────
[CmdletBinding(SupportsShouldProcess)]
param (
    [switch] $Force
)

Import-Module ActiveDirectory -ErrorAction Stop

# ─── Configuration ────────────────────────────────────────────────────────────
$DefaultOU     = "OU=TestGroups,DC=lab,DC=home,DC=net"
$DefaultDomain = "lab.home.net"

# ─── Group definitions ────────────────────────────────────────────────────────
# Members is optional — list of SamAccountNames to add on creation.
#
$Groups = @(
    @{
        Name        = "UGRP_Certify_FULL"
        Description = "Full Control Share Access Group"
        Members     = @("user_full")
    },
    @{
        Name        = "UGRP_Certify_MODIFY"
        Description = "Modify Share Access Group"
        Members     = @("user_modify")
    },
    @{
        Name        = "UGRP_Certify_READ"
        Description = "Read-Only Share Access Group"
        Members     = @("user_read")
    },
    @{
        Name        = "UGRP_API_FULL"
        Description = "API FULL ACCESS"
        Members     = @("API_FULL")
    },
    @{
        Name        = "UGRP_API_MODIFY"
        Description = "API Modify to some things"
        Members     = @("API_MODIFY")
    },
    @{
        Name        = "UGRP_API_READ"
        Description = "API READ-ONLY"
        Members     = @("API_READ")
    },
    @{
        Name        = "UGRP_RANDOM"
        Description = "Security Random test group"
        Members     = @("user_guest")
    }
)

# ─── Helpers ──────────────────────────────────────────────────────────────────
function Write-Status {
    param ([string]$Status, [string]$Message)
    $colors = @{ PASS = "Green"; FAIL = "Red"; SKIP = "Yellow"; INFO = "Cyan" }
    Write-Host "  [" -NoNewline
    Write-Host $Status -ForegroundColor $colors[$Status] -NoNewline
    Write-Host "] $Message"
}

function Test-OUExists {
    param ([string]$OU)
    try   { Get-ADOrganizationalUnit -Identity $OU | Out-Null; return $true }
    catch { return $false }
}

# ─── Preflight ────────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "  ── Domain Group Creation ─────────────────────────────" -ForegroundColor Magenta
Write-Host "  Domain : $DefaultDomain"
Write-Host "  OU     : $DefaultOU"
Write-Host "  Groups : $($Groups.Count)"
Write-Host "  ──────────────────────────────────────────────────────" -ForegroundColor Magenta
Write-Host ""

if (-not (Test-OUExists -OU $DefaultOU)) {
    Write-Status FAIL "OU not found: $DefaultOU"
    Write-Host "  Create it first or update `$DefaultOU in the script." -ForegroundColor Yellow
    exit 1
}

# ─── Main loop ────────────────────────────────────────────────────────────────
$Created = 0
$Skipped = 0
$Failed  = 0

foreach ($g in $Groups) {

    $name = $g.Name

    # Check if group already exists
    $existing = Get-ADGroup -Filter { Name -eq $name } -ErrorAction SilentlyContinue

    if ($existing -and -not $Force) {
        Write-Status SKIP "$name already exists — use -Force to overwrite"
        $Skipped++
        continue
    }

    if ($existing -and $Force) {
        try {
            if ($PSCmdlet.ShouldProcess($name, "Remove existing group")) {
                Remove-ADGroup -Identity $name -Confirm:$false
            }
        } catch {
            Write-Status FAIL "Could not remove existing $name`: $_"
            $Failed++
            continue
        }
    }

    try {
        $params = @{
            Name          = $name
            SamAccountName= $name
            GroupScope    = "Universal"
            GroupCategory = "Security"
            Description   = $g.Description
            Path          = $DefaultOU
        }

        if ($PSCmdlet.ShouldProcess($name, "Create AD group")) {
            New-ADGroup @params
            Write-Status PASS "Created: $name"
            $Created++

            # ── Add members if defined ────────────────────────────────────────
            if ($g.Members -and $g.Members.Count -gt 0) {
                foreach ($member in $g.Members) {
                    try {
                        Add-ADGroupMember -Identity $name -Members $member
                        Write-Status INFO "  └─ Added member: $member"
                    } catch {
                        Write-Status FAIL "  └─ Could not add member $member to $name`: $_"
                    }
                }
            }
        }

    } catch {
        Write-Status FAIL "Failed to create $name`: $_"
        $Failed++
    }
}

# ─── Summary ──────────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "  ── Summary ───────────────────────────────────────────" -ForegroundColor Magenta
Write-Host "  Created : $Created" -ForegroundColor Green
Write-Host "  Skipped : $Skipped" -ForegroundColor Yellow
Write-Host "  Failed  : $Failed"  -ForegroundColor $(if ($Failed -gt 0) { "Red" } else { "Gray" })
Write-Host "  ──────────────────────────────────────────────────────" -ForegroundColor Magenta
Write-Host ""