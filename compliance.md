# Compliance & Regulatory Standards Reference

This document serves as a cross-domain reference for compliance standards, certifications, and regulatory frameworks. The AI should check this table when populating the **Compliance & Regulatory** section of ARCHITECTURE.md and SECURITY.md.

> **Last Reviewed:** 2026-10-14 — Standards in rapidly evolving domains (e.g., EU AI Act, MiCA) should be re-verified periodically. Check official sources before citing version numbers.

---

## General / Cross-Domain

| Standard | Full Name | Scope | Applicability |
|---|---|---|---|
| GDPR | General Data Protection Regulation | Personal data privacy (EU) | Any system processing EU citizen data |
| KVKK | Kişisel Verilerin Korunması Kanunu | Personal data privacy (Turkey) | Any system processing Turkish citizen data |
| ISO/IEC 27001 | Information Security Management | Information security governance | All domains handling sensitive data |
| ISO 9001 | Quality Management Systems | Quality processes | Manufacturing, services, software |
| RoHS | Restriction of Hazardous Substances | Material restrictions | All physical/electronic products sold in EU |
| REACH | Registration, Evaluation of Chemicals | Chemical safety | Products containing chemicals (EU) |
| EU Cyber Resilience Act | Regulation (EU) 2024/2847 | Security-by-design, vulnerability handling, SBOM, and update support for products with digital elements | Hardware and software products sold in the EU; incident and vulnerability reporting from 2026-09-11, all obligations from 2027-12-11 |
| NIS2 | Directive (EU) 2022/2555 | Cybersecurity risk management and incident reporting | Essential and important entities in the EU (energy, transport, health, digital infrastructure, ICT service management, …) |

---

## Embedded Systems / IoT

| Standard | Scope |
|---|---|
| CE Marking (RED, LVD, EMC) | EU market access for electronic devices |
| FCC Part 15 | Radio frequency emissions (USA) |
| UL / IEC 62368-1 | Audio/video and IT equipment safety |
| IEC 60730 | Automatic electrical controls (household) |
| ETSI EN 303 645 | IoT cybersecurity baseline (EU) |
| EN 18031 | Harmonised standard (voluntary, listed with restrictions) for the RED cybersecurity requirements of Delegated Regulation (EU) 2022/30, which apply since 2025-08-01 |
| ISED RSS | Radio equipment certification (Canada, formerly Industry Canada / IC) |

## Hardware Design (PCB)

| Standard | Scope |
|---|---|
| IPC-2221 | Generic PCB design standard |
| IPC-2152 | Current-carrying capacity of printed board conductors |
| IPC-7351 | Component land pattern standard |
| IPC-4101 | Base materials for rigid and multilayer boards (slash sheets) |
| IPC-4761 | Via protection types (Type VII filled and capped for via-in-pad) |
| IPC-6012 | Qualification and performance of rigid printed boards (Class 1/2/3) |
| IPC-A-600 | Acceptability of bare printed boards |
| IPC-A-610 | Acceptability of electronic assemblies |
| IPC-2581 | Open fabrication and assembly data exchange format |
| IPC-D-356 | Bare-board electrical test netlist format |
| IEC 60664-1 | Insulation coordination for low-voltage equipment (clearance and creepage) |
| IEC 61010-1 | Safety of measurement, control, and laboratory equipment |
| CISPR 32 | EMC emissions of multimedia equipment (EN 55032 in the EU) |
| CISPR 11 | EMC emissions of industrial, scientific, and medical equipment (EN 55011 in the EU) |
| IEC 61000-4-2 | Electrostatic discharge immunity test |
| UL 94 | Flammability of PCB materials |
| IEC 61249-2-21 | Halogen-free base materials |
| JEDEC | Component packaging and handling |
| J-STD-020 / J-STD-033 | Moisture sensitivity classification and handling of SMD packages (IPC/JEDEC) |

## Industrial Automation

| Standard | Scope |
|---|---|
| IEC 61131-3 | PLC programming languages |
| IEC 61508 | Functional safety (SIL levels) |
| IEC 62061 | Safety of machinery — functional safety |
| ISO 13849 | Safety of machinery — Performance Level |
| IEC 60204-1 | Electrical equipment of machines (stop categories 0/1/2; emergency stop is category 0 or 1) |
| ISA-18.2 / IEC 62682 | Alarm management |
| IEC 62443 | Industrial network cybersecurity |
| ATEX / IECEx | Equipment in explosive atmospheres |

## Web / Mobile / Desktop Applications

| Standard | Scope |
|---|---|
| OWASP Top 10 | Web application security risks |
| OWASP ASVS | Application security verification |
| WCAG 2.2 Level AA | Web content accessibility (W3C Recommendation since Oct 2023) |
| PCI-DSS | Payment card data security |
| SOC 2 Type II | Service organization controls |
| HIPAA | Health data protection (USA) |
| COPPA | Children's online privacy (USA) |

## AI / ML

| Standard | Scope |
|---|---|
| EU AI Act | Risk-based AI regulation (EU) |
| IEEE 7000 | Ethical AI design |
| Model Cards (Google) | Model transparency documentation |
| Datasheets for Datasets | Dataset documentation standard |
| NIST AI RMF | AI risk management framework |
| ISO/IEC 42001 | AI management system (certifiable) |

## Data Engineering

| Standard | Scope |
|---|---|
| GDPR / CCPA | Data privacy, right to be forgotten, and masking |
| HIPAA | Health insurance portability and protected health info |
| SOC 2 Type II | Operational security, confidentiality, and data privacy |
| DAMA-DMBOK | Data management framework best practices |

## DevOps / Cloud

| Standard | Scope |
|---|---|
| SOC 2 Type II | Cloud service security/availability |
| CIS Benchmarks | Cloud/OS/container hardening |
| NIST SP 800-53 | Federal security controls |
| ISO/IEC 27017 | Cloud-specific security controls |
| CSA STAR | Cloud security certification |
| SLSA | Supply-chain Levels for Software Artifacts: build provenance and integrity |
| SBOM (SPDX / CycloneDX) | Software bill of materials formats |
| OpenTelemetry | Vendor-neutral telemetry (traces, metrics, logs) specification |

## Robotics

| Standard | Scope |
|---|---|
| ISO 10218-1/2 | Industrial robot safety |
| ISO 15066 | Collaborative robot safety |
| EU Machinery Regulation 2023/1230 | Machine safety (EU); replaces Directive 2006/42/EC from 2027-01-20 |
| ASTM F3218 | Small UAS (drone) standards |
| ROS REP Standards | ROS coordinate frames and conventions |

## FPGA & Digital Design

| Standard | Scope |
|---|---|
| IEEE 1076 | VHDL language standard |
| IEEE 1364 / 1800 | Verilog / SystemVerilog standards |
| DO-254 | FPGA in airborne systems |
| IEC 61508 | Safety-critical FPGA designs |

## Game Development

| Standard | Scope |
|---|---|
| ESRB / PEGI / USK | Age rating systems |
| Sony TRC / Microsoft XR / Nintendo Lotcheck | Platform certification |
| Apple App Store Guidelines | iOS distribution requirements |
| Google Play Policies | Android distribution requirements |

## AR / VR / XR (Extended Reality)

| Standard | Scope |
|---|---|
| OpenXR | Cross-platform portability standard for XR devices |
| WebXR Device API | Browser accessibility standard for XR hardware |
| W3C XAUR | Accessibility user requirements for XR applications |
| Meta Quest VRCs / Apple visionOS HIG | Platform-specific submission guidelines and standards |

## Cybersecurity

| Standard | Scope |
|---|---|
| NIST Cybersecurity Framework | Security risk management |
| MITRE ATT&CK | Threat intelligence framework |
| CIS Controls | Prioritized security actions |
| CVSS | Vulnerability severity scoring |
| ISO/IEC 27002 | Information security controls catalogue |

## Signal Processing / DSP

| Standard | Scope |
|---|---|
| IEEE 754 | Floating-point arithmetic |
| ITU-T / ITU-R | Audio/video codec standards |
| AES Standards | Professional audio engineering |
| IEC 61672 | Sound level measurement |
| ARINC 653 | Avionics partitioned RTOS application interface |
| DO-178C | Airborne software assurance |

## Systems Programming

| Standard | Scope |
|---|---|
| POSIX | Portable Operating System Interface standards |
| ISO/IEC C & C++ | C and C++ Programming Language Standards (e.g. C11, C++20) |
| MISRA C / CERT C | Guidelines and standards for safety-critical and secure systems |
| AUTOSAR C++14 | Guidelines for the use of C++14 in critical systems |
| Linux Kernel Coding Style | Coding style guidelines for Linux kernel contributors |

## Mechanical Engineering / CAD

| Standard | Scope |
|---|---|
| ASME Y14.5 | GD&T (geometric tolerancing) |
| ISO 2768 | General linear/angular tolerances |
| ISO 1101 | Geometrical tolerancing |
| ISO 898 | Mechanical properties of fasteners |
| IP Ratings (IEC 60529) | Enclosure ingress protection |

## Blockchain

| Standard | Scope |
|---|---|
| EIP / ERC Standards | Ethereum token and protocol standards |
| OpenZeppelin Standards | Smart contract security libraries |
| MiCA | EU crypto-assets regulation |
| AML / KYC | Anti-money laundering regulations |
| SEC / CFTC guidance | US securities and commodities regulation of digital assets |

## Network / Telecom

| Standard | Scope |
|---|---|
| IEEE 802.1Q / 802.1X / 802.3 | Ethernet, VLAN, NAC |
| IEEE 802.11ax/be | Wi-Fi 6 / Wi-Fi 7 |
| ITU-T | Telecom standards |
| TIA-942 | Data center infrastructure |

---

## QA / Test Automation

| Standard | Scope |
|---|---|
| ISO/IEC 29119 | International standard for software testing |
| IEEE 829 | Standard for software and system test documentation |
| ISTQB Guidelines | Worldwide standard for software testing certification and terminology |
| WCAG 2.2 Level AA | Web content accessibility rules for testing accessibility gates |

---

## Database Architect / DBA

| Standard | Scope |
|---|---|
| ACID | Standards for transactional reliability (Atomicity, Consistency, Isolation, Durability) |
| CAP Theorem | Trade-offs between Consistency, Availability, and Partition tolerance |
| TPC-C / TPC-H | Transaction processing and decision support benchmarks |
| GDPR Art 17 / Art 32 | Right to erasure (scrubbing/deletion) and security of data processing |

---

## Application Engineering / Technical Sales

| Standard | Scope |
|---|---|
| Directive 2006/114/EC | Misleading and comparative advertising (EU) |
| FTC Advertising Substantiation Policy | Reasonable basis for objective product claims before publication (USA) |
| EAR | Export Administration Regulations, 15 CFR 730–774: export control of dual-use goods, software, and technology (USA) |
| EU Dual-Use Regulation | Regulation (EU) 2021/821: export control of dual-use items (EU) |
| FCPA | Foreign Corrupt Practices Act: bribery of foreign officials (USA) |
| ISO 37001 | Anti-bribery management systems |
| JCGM 106 | Measurement uncertainty in conformity assessment |

---

## Product Management / Business Analysis

| Standard | Scope |
|---|---|
| Scrum Guide | Standard framework for Scrum rules, roles, and events |
| IIBA BABOK | Business Analysis Body of Knowledge standard |
| Agile Alliance Principles | Core principles for agile software development |
| Gherkin BDD | Standardized natural language syntax for behavior-driven development requirements |

---

## Security Compliance / DevSecOps

| Standard | Scope |
|---|---|
| ISO/IEC 27017 / 27018 | Cloud security controls and protection of PII in public clouds |
| SOC 2 Type II | Audit report for operational security, availability, and privacy controls |
| OWASP ASVS | Application Security Verification Standard |
| CIS Controls | Critical security controls checklist for securing systems |
| DORA | Regulation (EU) 2022/2554: ICT risk management, incident reporting, and third-party risk for financial entities (applies since 2025-01-17) |

---

## Cloud Architecture

| Standard | Scope |
|---|---|
| AWS Well-Architected Framework | 6-pillar cloud architecture review (Security, Reliability, Cost, etc.) |
| Azure Well-Architected Framework | Microsoft cloud architecture assessment framework |
| GCP Architecture Framework | Google Cloud design and operational best practices |
| SOC 2 Type II | Cloud service security and availability audit |
| ISO/IEC 27017 | Cloud-specific information security controls |
| CSA STAR | Cloud Security Alliance trust certification |
| NIST SP 800-53 | Federal security controls applicable to cloud environments |

---

## API Design & Integration

| Standard | Scope |
|---|---|
| OpenAPI Specification 3.1 | API contract definition standard (formerly Swagger) |
| JSON:API | JSON response format convention for REST APIs |
| RFC 9457 (Problem Details) | Standard error response format for HTTP APIs (obsoletes RFC 7807) |
| OAuth 2.0 / OpenID Connect | Authentication and authorization protocol standards |
| gRPC / Protocol Buffers | High-performance RPC service definition standard |
| RFC 9110 | HTTP semantics (obsoletes RFC 7231) |
| RFC 7519 | JSON Web Token (JWT) |
| WHATWG Fetch Standard | CORS and fetch semantics (supersedes W3C CORS) |

---

## UI/UX Design Engineering

| Standard | Scope |
|---|---|
| WCAG 2.2 Level AA | Web content accessibility guidelines |
| ISO 9241 | Ergonomics of human-system interaction |
| EN 301 549 | European ICT accessibility standard |
| Section 508 | US federal accessibility requirements |
| WAI-ARIA 1.2 | Accessible Rich Internet Applications specification |

---

## Mobile Native Development

| Standard | Scope |
|---|---|
| Apple App Store Review Guidelines | iOS app distribution and compliance requirements |
| Google Play Developer Policy | Android app distribution requirements |
| Apple Human Interface Guidelines | iOS/macOS design and interaction standards |
| Material Design 3 | Android/cross-platform UI design system guidelines |
| App Tracking Transparency (ATT) | iOS user privacy and tracking consent framework |
| OWASP Mobile Top 10 | Mobile application security risks |

---

## ERP & Enterprise Systems

| Standard | Scope |
|---|---|
| SOX (Sarbanes-Oxley) | Financial system internal controls and audit compliance |
| GxP (Good Practice) | Pharmaceutical/life sciences ERP validation |
| EDIFACT / X12 | Electronic Data Interchange standards for supply chain |
| GDPR / KVKK | Personal data protection in HR and CRM modules |

---

## Technical Writing & Documentation

| Standard | Scope |
|---|---|
| Diataxis Framework | Documentation content taxonomy (tutorials, how-to, reference, explanation) |
| Google Developer Documentation Style Guide | Technical writing style and formatting standard |
| Microsoft Writing Style Guide | Technical content voice, tone, and formatting rules |
| ASD-STE100 | Simplified Technical English for regulated industries |

---

## LLM / Generative AI Applications

| Standard | Scope |
|---|---|
| OWASP Top 10 for LLM Applications | Prompt injection, sensitive data disclosure, improper output handling, excessive agency, and other LLM risks (2025 edition) |
| NIST AI 600-1 | Generative AI profile of the NIST AI RMF |
| MITRE ATLAS | Adversarial threat knowledge base for AI systems |

---

## Automotive Software

| Standard | Scope |
|---|---|
| ISO 26262 | Road vehicles functional safety (ASIL A–D) |
| ISO 21448 | Safety of the intended functionality (SOTIF) |
| ISO/SAE 21434 | Road vehicles cybersecurity engineering |
| UN R155 | Cybersecurity management system for vehicle type approval |
| UN R156 | Software update management system for vehicle type approval |
| Automotive SPICE | Process assessment model for automotive software development |
| AUTOSAR | Classic and Adaptive platform architecture standards |
| ISO 14229 | Unified Diagnostic Services (UDS) |

---

## Medical Device Software

| Standard | Scope |
|---|---|
| IEC 62304 | Medical device software life cycle (safety classes A, B, C) |
| ISO 14971 | Risk management for medical devices |
| IEC 62366-1 | Usability engineering for medical devices |
| ISO 13485 | Quality management system for medical devices |
| EU MDR | Regulation (EU) 2017/745 on medical devices |
| FDA QMSR | 21 CFR Part 820 Quality Management System Regulation (incorporates ISO 13485, effective 2026-02-02) |
| FDA Section 524B | Cybersecurity requirements for cyber devices, including SBOM, in premarket submissions |
| IEC 81001-5-1 | Health software security activities in the product life cycle |
| HL7 FHIR | Healthcare data exchange standard |
| DICOM | Medical imaging data and communication standard |

---

## Practices & Guidelines (non-normative)

Vendor methodologies and community guidelines that personas cite. They are not certifiable standards, so they never appear in the Compliance & Regulatory section of ARCHITECTURE.md as obligations.

| Practice | Domain | Source |
|---|---|---|
| XR Health & Safety guidelines | AR / VR / XR | Platform comfort guidance (Meta, Apple) |
| Data Quality SLA | Data Engineering | Team-defined completeness, accuracy, and timeliness targets |
| Medallion Architecture guidelines | Data Engineering | Databricks lakehouse layering (Bronze, Silver, Gold) |
| SAP / Microsoft Dynamics implementation best practices | ERP & Enterprise Systems | Vendor implementation methodologies (SAP Activate, Success by Design) |
| AMD UltraFast Design Methodology / Intel FPGA design guidelines | FPGA & Digital Design | Vendor timing-closure and design methodology guides |
| Game Accessibility Guidelines | Game Development | gameaccessibilityguidelines.com |
| ABI stability guidelines | Systems Programming | Library and kernel ABI versioning practices |
| Keep a Changelog | Technical Writing & Documentation | keepachangelog.com |
| W3C Design Tokens Format Specification | UI/UX Design Engineering | W3C Design Tokens Community Group draft |
