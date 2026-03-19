# Chatbot Refactor - Phase Tracking

## Overview
Track all refactor phases for the chatbot project transformation.

**Started**: 2026-03-19
**Status**: In Progress

---

## Phase 1: Data Layer Migration
**Status**: ✅ Completed
**Goal**: Replace PostgreSQL/Redis with in-memory storage

### Changes:
- ✅ Create `lib/db/memory-store.ts` - In-memory data structures (488 lines)
- ✅ Refactor `lib/db/queries.ts` - Now re-exports from memory-store (26 lines)
- ✅ Redis resumable stream logic - Already has graceful fallback

### Data Structures to Migrate:
| Entity | Current Storage | New Storage |
|--------|----------------|-------------|
| User | PostgreSQL | `Map<string, User>` |
| Chat | PostgreSQL | `Map<string, Chat>` |
| Message | PostgreSQL | `Map<string, DBMessage[]>` |
| Vote | PostgreSQL | `Map<string, Vote>` |
| Document | PostgreSQL | `Map<string, Document>` |
| Suggestion | PostgreSQL | `Map<string, Suggestion>` |
| Stream | PostgreSQL | `Map<string, Stream>` |

---

## Phase 2: Model System Enhancement
**Status**: ✅ Completed
**Goal**: Add reasoning capability flag and conditional UI

### Changes:
- ✅ Add `supportsReasoning` flag to `ChatModel` type
- ✅ Update model list with reasoning capabilities
- ✅ Keep GPT-5 Mini, Gemini 3 Pro, Claude 3.7 Sonnet
- ✅ Add Aliyun Qwen models (qwen-max, qwen-plus)
- ✅ Reasoning UI already conditional (shows only when reasoning content exists)

---

## Phase 3: UI Enhancement
**Status**: ✅ Completed
**Goal**: Add web search button to chat input

### Changes:
- ✅ Create `WebSearchButton` component in `multimodal-input.tsx`
- ✅ Add search trigger placeholder (logs to console)
- ✅ Button matches existing UI patterns (same as attachments button)

---

## Phase 4: Aliyun Integration
**Status**: ✅ Completed
**Goal**: Integrate @ai-sdk/alibaba for Aliyun model support

### Findings:
- ✅ `@ai-sdk/alibaba` official package available
- ✅ Supports Qwen series models
- ✅ Supports thinking/reasoning mode
- ✅ Supports streaming

### Changes:
- ✅ Add `@ai-sdk/alibaba` import to providers.ts
- ✅ Add Aliyun provider configuration in getLanguageModel()
- ✅ Add Qwen models to model list (qwen-max, qwen-plus)
- ✅ Support alibaba/ prefixed model IDs

---

## Phase 5: Verification & Testing
**Status**: ⏳ Pending
**Goal**: Ensure all changes compile and work correctly

### Checks:
- [ ] TypeScript compilation clean
- [ ] Biome lint pass
- [ ] Playwright tests pass
- [ ] Manual UI verification

---

## Technical Decisions Log

### Decision 1: In-Memory Storage
**Date**: 2026-03-19
**Choice**: Use JavaScript `Map` objects for data storage
**Rationale**: 
- Simplest implementation for demo/development
- No external dependencies
- Data lost on restart (acceptable for use case)
- Type-safe with TypeScript interfaces

### Decision 2: Keep Vercel AI SDK Gateway
**Date**: 2026-03-19
**Choice**: Continue using `@ai-sdk/gateway` for model access
**Rationale**:
- Already integrated and working
- Supports all required providers
- Aliyun can be added via official package

---

## File Change Log

| File | Change Type | Description |
|------|-------------|-------------|
| `REFACTOR-PHASES.md` | New | Phase tracking metadata |
| `lib/db/memory-store.ts` | ✅ Created | In-memory data store implementation (488 lines) |
| `lib/db/queries.ts` | ✅ Refactored | Now re-exports from memory-store (26 lines) |
| `lib/ai/models.ts` | ✅ Updated | Added reasoning capability flag, updated model list |
| `lib/ai/providers.ts` | ✅ Updated | Added Aliyun provider support |
| `components/multimodal-input.tsx` | ✅ Updated | Added web search button |
| `components/message-reasoning.tsx` | No Change | Already conditional rendering
