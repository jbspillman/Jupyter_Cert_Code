# ─────────────────────────────────────────────────────────────────────────────
# New-DomainUsers.ps1
# Creates predefined domain user accounts in Active Directory.
#
# Requirements:
#   - Run on a Domain Controller or machine with RSAT AD module installed
#   - Run as Domain Admin (or account with user-creation rights)
#
# Usage:
#   .\New-DomainUsers.ps1
#   .\New-DomainUsers.ps1 -WhatIf        # dry run, no changes made
#   .\New-DomainUsers.ps1 -Force         # overwrite existing accounts
# ─────────────────────────────────────────────────────────────────────────────
[CmdletBinding(SupportsShouldProcess)]
param (
    [switch] $Force
)

Import-Module ActiveDirectory -ErrorAction Stop

# ─── Configuration ────────────────────────────────────────────────────────────
$DefaultPassword = "Labpass123!"           # must meet domain complexity policy
$DefaultOU       = "OU=TestUsers,DC=lab,DC=home,DC=net"
$DefaultDomain   = "lab.home.net"

# ─── User definitions ─────────────────────────────────────────────────────────
# Add or remove entries here as needed.
# Password is optional per-user — falls back to $DefaultPassword if omitted.
#
$Users = @(
    @{ SamAccount = "user_full"; FirstName = "user"; LastName = "full"; Description = "Full Control test account"},
    @{ SamAccount = "user_modify"; FirstName = "user"; LastName = "modify"; Description = "Modify test account"},
    @{ SamAccount = "user_read"; FirstName = "user"; LastName = "read"; Description = "Read-only test account"},
    @{ SamAccount = "api_full"; FirstName = "API"; LastName = "FULL"; Description = "API Full Access test account"},
    @{ SamAccount = "api_modify"; FirstName = "API"; LastName = "MODIFY"; Description = "API Modify test account"},
    @{ SamAccount = "api_read";  FirstName = "API"; LastName = "READ"; Description = "API Read-Only test account"},
    @{ SamAccount = "user_guest"; FirstName = "user"; LastName = "guest"; Description = "Guest Account"}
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
Write-Host "  ── Domain User Creation ──────────────────────────────" -ForegroundColor Magenta
Write-Host "  Domain : $DefaultDomain"
Write-Host "  OU     : $DefaultOU"
Write-Host "  Users  : $($Users.Count)"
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

foreach ($u in $Users) {

    $sam         = $u.SamAccount
    $displayName = "$($u.FirstName)_$($u.LastName)"
    $upn         = "$sam@$DefaultDomain"
    $securePass  = ConvertTo-SecureString($DefaultPassword) -AsPlainText -Force

    # Check if user already exists
    $existing = Get-ADUser -Filter { SamAccountName -eq $sam } -ErrorAction SilentlyContinue

    if ($existing -and -not $Force) {
        Write-Status SKIP "$sam already exists — use -Force to overwrite"
        $Skipped++
        continue
    }

    if ($existing -and $Force) {
        try {
            if ($PSCmdlet.ShouldProcess($sam, "Remove existing user")) {
                Remove-ADUser -Identity $sam -Confirm:$false
            }
        } catch {
            Write-Status FAIL "Could not remove existing $sam`: $_"
            $Failed++
            continue
        }
    }

    try {
        $params = @{
            SamAccountName        = $sam
            UserPrincipalName     = $upn
            GivenName             = $u.FirstName
            Surname               = $u.LastName
            DisplayName           = $sam
            Description           = $u.Description
            Name                  = $displayName
            AccountPassword       = $securePass
            Path                  = $DefaultOU
            Enabled               = $true
            PasswordNeverExpires  = $true
            ChangePasswordAtLogon = $false
        }

        if ($PSCmdlet.ShouldProcess($sam, "Create AD user")) {
            New-ADUser @params
            Write-Status PASS "Created: $sam ($upn)"
            $Created++
        }

    } catch {
        Write-Status FAIL "Failed to create $sam`: $_"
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