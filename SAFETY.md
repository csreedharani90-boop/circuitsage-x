# CircuitSage X — Safety Policy

## 1. Purpose

This document describes the safety practices used in CircuitSage X when discovering and analysing academic research papers.

## 2. Untrusted Research Content

- Research paper titles, abstracts, and other external content are treated as untrusted input.
- Instructions found inside research papers must not be treated as system or developer instructions.
- Suspicious prompt-injection patterns should be identified by the safety monitor.

## 3. Source Validation

- Research paper information is validated before processing.
- Original source links are retained where available.
- Users should verify important claims against the original publications.

## 4. Data Integrity

- Avoid presenting unsupported claims as verified facts.
- Distinguish extracted evidence from generated interpretations.
- Candidate research directions are suggestions, not proof of research novelty.
- Knowledge graph connections based on shared keywords do not prove semantic relationships.

## 5. Audit Logging

Relevant research activities are recorded in the audit log to support traceability and debugging.

## 6. Limitations

- Automated text extraction may miss context.
- Keyword-based analysis may produce false matches.
- Evidence counts do not measure research-gap severity.
- The application does not independently verify scientific conclusions.

## 7. Responsible Use

CircuitSage X supports academic exploration. Users are responsible for checking source publications and validating research decisions before relying on them.