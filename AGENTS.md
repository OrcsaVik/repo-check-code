# AGENTS.md - Chatbot Project Guide

## Project Overview

Next.js 16 AI chatbot application with App Router, Vercel AI SDK, Drizzle ORM (PostgreSQL), and Tailwind CSS v4. Uses pnpm as package manager.

## Build & Development Commands

```bash
# Development
pnpm dev              # Start dev server with Turbo mode

# Build & Production
pnpm build            # Run DB migrations + build Next.js
pnpm start            # Start production server

# Linting & Formatting (Biome via ultracite)
pnpm check           # Check for issues without fixing
pnpm fix             # Auto-format and fix code

# Database (Drizzle ORM)
pnpm db:generate     # Generate migration files
pnpm db:migrate      # Run migrations
pnpm db:push         # Push schema changes to DB
pnpm db:pull         # Pull DB schema to code
pnpm db:studio       # Open Drizzle Studio GUI
pnpm db:check        # Check migration status
pnpm db:up           # Run pending migrations

# Testing (Playwright)
pnpm test                                    # Run all e2e tests
pnpm exec playwright test tests/e2e/chat.test.ts  # Run single test file
pnpm exec playwright test --grep "chat"      # Run tests matching pattern

# Versioning (Changesets)
pnpm changeset       # Create a changeset
pnpm version         # Bump versions
pnpm release         # Create release tag
```

## Code Style Guidelines

### TypeScript

- **Strict mode** enabled - no `any`, no `@ts-ignore`
- Use `import type` for type-only imports
- Use `export type` for exported types
- Prefer `T[]` over `Array<T>` for simple arrays
- Use `as const` instead of literal types
- No enums - use union types or `as const` objects
- No non-null assertions (`!`) - handle nullability explicitly

### Imports & Modules

```typescript
// ✅ Type imports first, then value imports
import type { Vote } from "@/lib/db/schema";
import { Chat } from "@/components/chat";

// ✅ Use @/ path alias for absolute imports
import { fetcher } from "@/lib/utils";
```

### React Components

- Functional components only (no classes)
- Use `"use client"` directive for client components
- No components defined inside other components
- Use arrow functions for components
- Props destructuring in function signature

```typescript
export function ComponentName({
  prop1,
  prop2,
}: {
  prop1: string;
  prop2: number;
}) {
  return <div />;
}
```

### Styling (Tailwind CSS v4)

- Use `cn()` utility from `@/lib/utils` for class merging
- Component library: shadcn/ui (components in `@/components/ui`)
- Use CSS variables for theming
- Responsive design: mobile-first approach

### Error Handling

```typescript
// ✅ Comprehensive error handling
try {
  const result = await fetchData();
  return { success: true, data: result };
} catch (error) {
  console.error('API call failed:', error);
  return { success: false, error: error.message };
}

// ❌ Never swallow errors
try {
  return await fetchData();
} catch (e) {
  console.log(e);
}
```

### Testing (Playwright)

- Test files in `tests/e2e/` directory
- Use `data-testid` attributes for selectors
- Group tests with `test.describe()`
- Avoid focused tests (`test.only`)

```typescript
import { expect, test } from "@playwright/test";

test.describe("Feature Name", () => {
  test("should do something", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByTestId("element")).toBeVisible();
  });
});
```

### Accessibility (a11y)

- Always include `lang` attribute on `<html>`
- Use semantic HTML elements over ARIA roles
- Include `title` attributes on iframes and SVGs
- Accompany `onClick` with keyboard handlers
- Ensure labels are associated with inputs

### Key Patterns

- **Data fetching**: SWR for client-side, React Server Components for SSR
- **State management**: React hooks + SWR cache
- **AI integration**: Vercel AI SDK with streaming
- **Database**: Drizzle ORM with PostgreSQL
- **Auth**: NextAuth v5 (beta)

## File Structure

```
├── app/                    # Next.js App Router pages
│   ├── (auth)/            # Auth-related routes
│   └── (chat)/            # Chat routes
├── components/            # React components
│   └── ui/               # shadcn/ui primitives
├── lib/                   # Utilities & core logic
│   ├── ai/               # AI SDK integration
│   ├── db/               # Drizzle schema & migrations
│   └── utils.ts          # Shared utilities
├── hooks/                 # Custom React hooks
├── tests/                 # Playwright e2e tests
└── public/               # Static assets
```

## Environment Variables

Required in `.env.local`:
- `AUTH_SECRET` - NextAuth secret
- `AI_GATEWAY_API_KEY` - Vercel AI Gateway key
- `BLOB_READ_WRITE_TOKEN` - Vercel Blob storage
- `POSTGRES_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string

## Cursor Rules

See `.cursor/rules/ultracite.mdc` for comprehensive linting rules covering:
- Accessibility (a11y) requirements
- Code complexity & quality standards
- React/JSX best practices
- TypeScript conventions
- Next.js specific rules
- Testing patterns
