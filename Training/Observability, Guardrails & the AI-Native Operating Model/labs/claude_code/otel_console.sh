#!/usr/bin/env bash
# Start Claude Code with telemetry printed to the terminal. Usage: source otel_console.sh && claude
# Console output is for learning only. In production, send OTLP to a collector instead.
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=console
export OTEL_LOGS_EXPORTER=console
export OTEL_METRIC_EXPORT_INTERVAL=10000   # 10 s instead of 60 s, so you see metrics during the lab
export OTEL_LOGS_EXPORT_INTERVAL=5000
# Traces are a beta: both variables below are needed, plus a traces exporter.
export CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1
export OTEL_TRACES_EXPORTER=console
# Content stays redacted unless you opt in. Leave these unset for the first run, then compare.
# export OTEL_LOG_USER_PROMPTS=1
# export OTEL_LOG_TOOL_DETAILS=1
echo "Telemetry on (console). Now run: claude --debug-file /tmp/claude-otel.log"
