# Start Claude Code with telemetry printed to the terminal. Usage: . .\otel_console.ps1 ; claude
# Console output is for learning only. In production, send OTLP to a collector instead.
$env:CLAUDE_CODE_ENABLE_TELEMETRY = "1"
$env:OTEL_METRICS_EXPORTER = "console"
$env:OTEL_LOGS_EXPORTER = "console"
$env:OTEL_METRIC_EXPORT_INTERVAL = "10000"   # 10 s instead of 60 s
$env:OTEL_LOGS_EXPORT_INTERVAL = "5000"
# Traces are a beta: both variables below are needed, plus a traces exporter.
$env:CLAUDE_CODE_ENHANCED_TELEMETRY_BETA = "1"
$env:OTEL_TRACES_EXPORTER = "console"
# Content stays redacted unless you opt in. Leave these unset for the first run, then compare.
# $env:OTEL_LOG_USER_PROMPTS = "1"
# $env:OTEL_LOG_TOOL_DETAILS = "1"
Write-Host "Telemetry on (console). Now run: claude --debug-file $env:TEMP\claude-otel.log"
