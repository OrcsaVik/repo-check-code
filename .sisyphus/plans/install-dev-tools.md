# Installation Plan: Dev Tools Setup

## TL;DR

> **Quick Summary**: Install pnpm package manager, TypeScript compiler, and TypeScript Language Server (LSP) for development environment setup.
> 
> **Deliverables**:
> - pnpm package manager installed
> - TypeScript compilation working
> - LSP server for TypeScript support
> - Project dependencies installed
> 
> **Estimated Effort**: Short
> **Parallel Execution**: NO (sequential installation required)
> **Critical Path**: pnpm → dependencies → tsc → LSP

---

## Context

### Original Request
"Help me to install lap to support the ts and phnom pkg manage and compile env for ts and when install 1st to check cur if exist and do not immediately to implement and make plan to observe"

### Interview Summary
**Key Discussions**:
- User wants LSP for TypeScript support
- User wants pnpm package manager
- User wants TypeScript compilation environment
- Must check current state before installing (done)
- Must create plan before implementing (done)

**Research Findings**:
- Node.js v20.20.1 ✅ installed
- npm 10.8.2 ✅ installed
- pnpm ❌ NOT installed
- tsc ❌ NOT installed (in PATH)
- typescript-language-server ❌ NOT installed
- node_modules ❌ NOT installed (dependencies not run)

### Current Environment State
| Tool | Status | Location |
|------|--------|----------|
| Node.js | ✅ v20.20.1 | /root/.nvm/versions/node/v20.20.1/bin/node |
| npm | ✅ 10.8.2 | /root/.nvm/versions/node/v20.20.1/bin/npm |
| pnpm | ❌ Missing | - |
| tsc | ❌ Missing | - |
| typescript-language-server | ❌ Missing | - |
| node_modules | ❌ Missing | /var/local/chatAI/chatbot/ |

---

## Work Objectives

### Core Objective
Set up complete TypeScript development environment with pnpm and LSP support for the chatbot project.

### Concrete Deliverables
- pnpm installed and working
- Project dependencies installed (node_modules)
- TypeScript compiler (tsc) available via pnpm exec
- typescript-language-server installed globally or locally

### Definition of Done
- [ ] `pnpm --version` returns version
- [ ] `pnpm exec tsc --noEmit` runs without errors
- [ ] `typescript-language-server --version` returns version
- [ ] `pnpm check` runs Biome linter successfully

### Must Have
- pnpm package manager matching `"packageManager": "pnpm@9.12.3"` in package.json
- TypeScript compilation environment
- LSP server for editor integration

### Must NOT Have (Guardrails)
- Do NOT modify package.json dependencies
- Do NOT run `pnpm build` (requires database)
- Do NOT install conflicting package managers

---

## Verification Strategy (MANDATORY)

### QA Policy
Every task MUST include agent-executed QA scenarios.

**Verification Methods**:
- **CLI tools**: Use interactive_bash (tmux) - Run command, validate output
- **TypeScript**: Use Bash (pnpm exec tsc) - Run type check, assert no errors
- **LSP**: Use Bash (typescript-language-server --version) - Verify installed

---

## Execution Strategy

### Sequential Execution

```
Wave 1 (Sequential - each depends on previous):
├── Task 1: Install pnpm globally via npm
├── Task 2: Run pnpm install in project directory
├── Task 3: Verify TypeScript compilation (pnpm exec tsc)
└── Task 4: Install and verify typescript-language-server

Critical Path: Task 1 → Task 2 → Task 3 → Task 4
Estimated Time: 2-5 minutes (depending on network)
```

---

## TODOs

- [ ] 1. Install pnpm globally via npm

  **What to do**:
  - Run `npm install -g pnpm@9.12.3` to install pnpm globally
  - Verify installation with `pnpm --version`

  **Must NOT do**:
  - Do NOT use sudo (running as root)
  - Do NOT install a different version than 9.12.3

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []
  - **Reason**: Simple global package installation

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: Tasks 2, 3, 4
  - **Blocked By**: None (first task)

  **References**:
  - `package.json:127` - `"packageManager": "pnpm@9.12.3"`

  **Acceptance Criteria**:
  - [ ] `pnpm --version` returns `9.12.3` or compatible version

  **QA Scenarios**:
  ```
  Scenario: pnpm installed successfully
    Tool: Bash
    Preconditions: npm is available
    Steps:
      1. Run `npm install -g pnpm@9.12.3`
      2. Run `pnpm --version`
    Expected Result: Version output shows 9.x.x
    Evidence: Terminal output
  ```

---

- [ ] 2. Install project dependencies with pnpm

  **What to do**:
  - Navigate to `/var/local/chatAI/chatbot`
  - Run `pnpm install` to install all dependencies
  - Verify node_modules directory is created

  **Must NOT do**:
  - Do NOT modify package.json
  - Do NOT use npm install (project uses pnpm)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []
  - **Reason**: Standard dependency installation

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: Tasks 3, 4
  - **Blocked By**: Task 1 (pnpm must be installed)

  **References**:
  - `package.json` - All dependencies listed
  - `pnpm-lock.yaml` - Lock file for reproducible builds

  **Acceptance Criteria**:
  - [ ] `ls /var/local/chatAI/chatbot/node_modules` shows installed packages
  - [ ] No critical errors during installation

  **QA Scenarios**:
  ```
  Scenario: Dependencies installed
    Tool: Bash
    Preconditions: pnpm is installed
    Steps:
      1. Run `cd /var/local/chatAI/chatbot && pnpm install`
      2. Run `ls node_modules | head -20`
    Expected Result: node_modules directory exists with packages
    Evidence: Directory listing
  ```

---

- [ ] 3. Verify TypeScript compilation

  **What to do**:
  - Run `cd /var/local/chatAI/chatbot && pnpm exec tsc --noEmit`
  - Check for TypeScript compilation errors
  - Report any type errors found

  **Must NOT do**:
  - Do NOT modify source files to fix errors (report only)
  - Do NOT skip type checking

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []
  - **Reason**: Verification task

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: Task 4
  - **Blocked By**: Task 2 (dependencies must be installed)

  **References**:
  - `tsconfig.json` - TypeScript configuration

  **Acceptance Criteria**:
  - [ ] TypeScript compiler runs successfully
  - [ ] Any errors are reported (expected due to missing @ai-sdk/alibaba package)

  **QA Scenarios**:
  ```
  Scenario: TypeScript compilation check
    Tool: Bash
    Preconditions: Dependencies are installed
    Steps:
      1. Run `cd /var/local/chatAI/chatbot && pnpm exec tsc --noEmit 2>&1 | head -50`
    Expected Result: Compiler runs, may show type errors (expected)
    Evidence: Compilation output
  ```

---

- [ ] 4. Install and verify typescript-language-server

  **What to do**:
  - Install typescript-language-server globally: `npm install -g typescript-language-server typescript`
  - Verify installation with `typescript-language-server --version`

  **Must NOT do**:
  - Do NOT install duplicate TypeScript (already in devDependencies)

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: []
  - **Reason**: Global tool installation

  **Parallelization**:
  - **Can Run In Parallel**: NO
  - **Blocks**: None (final task)
  - **Blocked By**: Task 3

  **Acceptance Criteria**:
  - [ ] `typescript-language-server --version` returns version

  **QA Scenarios**:
  ```
  Scenario: LSP server installed
    Tool: Bash
    Preconditions: npm is available
    Steps:
      1. Run `npm install -g typescript-language-server typescript`
      2. Run `typescript-language-server --version`
    Expected Result: Version output displayed
    Evidence: Terminal output
  ```

---

## Final Verification Wave

- [ ] F1. **Environment Verification** — `quick`
  
  Run all verification commands and confirm setup is complete.

  **Verification Commands**:
  ```bash
  pnpm --version           # Should show 9.x.x
  ls node_modules | wc -l  # Should show >0
  pnpm exec tsc --version  # Should show 5.x.x
  typescript-language-server --version  # Should show version
  pnpm check               # Should run Biome linter
  ```

  Output: `pnpm [OK] | node_modules [OK] | tsc [OK] | LSP [OK] | VERDICT`

---

## Success Criteria

### Verification Commands
```bash
# All should succeed:
pnpm --version                    # pnpm installed
ls node_modules                   # dependencies installed
pnpm exec tsc --noEmit           # TypeScript compiles
typescript-language-server --version  # LSP available
pnpm check                        # Linter runs
```

### Final Checklist
- [ ] pnpm installed and working
- [ ] Project dependencies installed
- [ ] TypeScript compiler available
- [ ] LSP server installed
- [ ] No critical installation errors
