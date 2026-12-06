[CmdletBinding()]
param(
    [string]$Image = "campaigniq:local",
    [string]$ContainerName = "campaigniq-smoke",
    [int]$Port = 7860,
    [int]$ContainerPort = 7860,
    [int]$TimeoutSeconds = 180
)

$ErrorActionPreference = "Stop"
$baseUrl = "http://127.0.0.1:$Port"

function Assert-True([bool]$Condition, [string]$Message) {
    if (-not $Condition) {
        throw $Message
    }
}

$existingContainer = docker ps -a --filter "name=^/$ContainerName$" --format "{{.Names}}"
if ($existingContainer) {
    docker rm -f $ContainerName | Out-Null
}

docker run -d --name $ContainerName `
    --env "PORT=$ContainerPort" `
    --publish "${Port}:$ContainerPort" `
    $Image | Out-Null

try {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    do {
        try {
            $rootResponse = Invoke-WebRequest -Uri "$baseUrl/" -UseBasicParsing
            break
        } catch {
            if ((Get-Date) -ge $deadline) {
                throw "CampaignIQ did not become ready within $TimeoutSeconds seconds."
            }
            Start-Sleep -Seconds 1
        }
    } while ($true)

    Assert-True (
        $rootResponse.StatusCode -eq 200
    ) "Frontend root did not return HTTP 200."
    Assert-True (
        $rootResponse.Content.Contains("CampaignIQ")
    ) "Frontend root did not contain the CampaignIQ application."

    $health = Invoke-RestMethod -Uri "$baseUrl/api/health"
    Assert-True (
        $health.status -eq "ok" -and
        $health.service -eq "campaigniq-api" -and
        $health.readiness -eq "ready"
    ) "The health endpoint returned an unexpected response."

    $validPayload = @{
        age = 42
        job = "admin."
        marital = "married"
        education = "secondary"
        default = "no"
        balance = 1200
        housing = "no"
        loan = "no"
        contact = "cellular"
        pdays = -1
        previous = 0
        poutcome = "unknown"
    }

    $validResult = Invoke-RestMethod `
        -Uri "$baseUrl/api/predict" `
        -Method Post `
        -ContentType "application/json" `
        -Body ($validPayload | ConvertTo-Json -Compress)

    Assert-True (
        $validResult.prediction -in @("no", "yes") -and
        $validResult.probability -ge 0 -and
        $validResult.probability -le 1
    ) "The valid prediction returned an unexpected response."

    $invalidPayload = $validPayload.Clone()
    $invalidPayload.age = 17
    $invalidStatus = $null
    try {
        Invoke-RestMethod `
            -Uri "$baseUrl/api/predict" `
            -Method Post `
            -ContentType "application/json" `
            -Body ($invalidPayload | ConvertTo-Json -Compress) | Out-Null
    } catch {
        $invalidStatus = [int]$_.Exception.Response.StatusCode
    }
    Assert-True (
        $invalidStatus -eq 422
    ) "Invalid prediction input did not return HTTP 422."

    [pscustomobject]@{
        RootStatus = $rootResponse.StatusCode
        Health = $health
        Prediction = $validResult
        InvalidStatus = $invalidStatus
    } | Format-List
} finally {
    docker rm -f $ContainerName | Out-Null
}
