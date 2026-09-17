# Module header examples

Worked headers across the file types you will meet in a typical backend plus frontend project. Field semantics are defined in `../SKILL.md`. The examples use a fictional e-commerce platform; swap the domain names for your own.

## Python

### Service

```python
"""[domains/orders/service.py]
DOMAIN:     orders
PURPOSE:    Cart lifecycle, checkout, order placement, fulfilment transitions.
PUBLIC:     create_cart, add_item, update_quantity, checkout,
            place_order, cancel_order, list_orders, get_order
EMITS:      cart.updated, order.placed, order.cancelled, order.fulfilled
DEPENDS:    shared.event_emitter, shared.access_control,
            domains.catalog (read-only inventory checks),
            domains.payments (charge on checkout),
            domains.shipping (rate quote on checkout)
INVARIANTS: tenant_id-scoped (RLS); checkout idempotent on (cart_id, request_id);
            order totals snapshot at place_order; cart auto-expires after 30 days.
SKILLS:     order-lifecycle, event-emission-taxonomy, backend-conventions
"""
```

### ORM model

```python
"""[domains/catalog/models.py]
DOMAIN:     catalog
PURPOSE:    SQLAlchemy ORM for products, variants, categories, inventory levels.
PUBLIC:     Product, Variant, Category, InventoryLevel
EMITS:      —
DEPENDS:    shared.models.base, shared.enums
INVARIANTS: soft-delete via deleted_at; UUID PK; price stored in minor units (cents);
            inventory level is a snapshot, write-through cache invalidated on change.
SKILLS:     database-conventions, pricing-rules
"""
```

### Pydantic schemas

```python
"""[domains/catalog/schemas.py]
DOMAIN:     catalog
PURPOSE:    Request and response DTOs for the catalog API.
PUBLIC:     ProductCreate, ProductRead, ProductUpdate, VariantRead, CategoryRead
EMITS:      —
DEPENDS:    shared.schemas.base
INVARIANTS: prices validated as non-negative integers (minor units); slugs lower-case.
SKILLS:     backend-conventions
"""
```

### API router

```python
"""[domains/payments/api.py]
DOMAIN:     payments
PURPOSE:    REST endpoints for payment methods, charges, refunds, and webhooks.
PUBLIC:     router (FastAPI APIRouter)
EMITS:      —    # routes delegate to payment_service which emits
DEPENDS:    domains.payments (façade), shared.deps.get_current_user
INVARIANTS: webhook signatures verified before any state change;
            idempotency-key header required on every POST;
            refunds capped at original charge amount.
SKILLS:     backend-conventions, payment-pci-compliance
"""
```

### Worker

```python
"""[domains/notifications/worker.py]
DOMAIN:     notifications
PURPOSE:    Consumes notification jobs from the queue and dispatches email, SMS, and push.
PUBLIC:     run_worker, handle_job
EMITS:      notification.sent, notification.failed
DEPENDS:    shared.queue, shared.event_emitter, domains.accounts (recipient preferences)
INVARIANTS: at-least-once delivery; handle_job idempotent on job_id; retries capped at 5 with backoff.
SKILLS:     backend-conventions, event-emission-taxonomy
"""
```

### Domain façade (`__init__.py` that re-exports)

```python
"""[domains/orders/__init__.py]
DOMAIN:     orders
PURPOSE:    Public façade of the orders domain; the only module outside callers may import.
PUBLIC:     Order, OrderItem, Cart, OrderRead, CartRead, create_cart, checkout, place_order, router
EMITS:      —
DEPENDS:    —
INVARIANTS: import-linter contract forbids importing orders internals from outside this package.
SKILLS:     backend-conventions
"""
```

## TypeScript / TSX

### React component

```tsx
/**
 * [features/orders/components/checkout-dialog.tsx]
 * DOMAIN:  orders
 * PURPOSE: Multi-step checkout: cart review, shipping address, payment method, confirmation.
 * PUBLIC:  <CheckoutDialog open onOpenChange cartId />
 * USES:    react-hook-form + zod, shadcn Dialog/Form, useCart, useCheckout, useShippingRates
 * I18N:    checkout.*, common.errors.*
 * SKILLS:  form-patterns, frontend-design
 */
```

### React Query hook

```ts
/**
 * [features/orders/hooks/use-orders.ts]
 * DOMAIN:  orders
 * PURPOSE: React Query hooks for cart and order operations.
 * PUBLIC:  useCart, useAddToCart, useCheckout, useOrders, useOrder, useCancelOrder
 * USES:    @tanstack/react-query, lib/api/orders
 * I18N:    —
 * SKILLS:  frontend-design
 */
```

### API client

```ts
/**
 * [lib/api/orders.ts]
 * DOMAIN:  orders
 * PURPOSE: Typed fetch wrappers for the /orders and /carts endpoints.
 * PUBLIC:  getCart, addToCart, checkout, listOrders, getOrder, cancelOrder
 * USES:    lib/api/client (auth header, base URL), types/orders
 * I18N:    —
 * SKILLS:  frontend-design
 */
```

## Other languages

Same fields, the language's own block comment. Go example:

```go
// [internal/orders/service.go]
// DOMAIN:     orders
// PURPOSE:    Cart lifecycle, checkout, and order placement.
// PUBLIC:     NewService, (*Service).Checkout, (*Service).PlaceOrder
// EMITS:      order.placed, order.cancelled
// DEPENDS:    internal/shared/events, internal/catalog (inventory read)
// INVARIANTS: tenant-scoped; PlaceOrder idempotent on request ID.
// SKILLS:     backend-conventions
package orders
```

## Where headers are required

A location table adapted from a FastAPI plus Next.js monorepo. Adjust the globs to your layout; the principle is "every file that owns behaviour, no ceremony on the rest".

| Required | Optional or skipped |
|---|---|
| `backend/app/domains/**/*.py` | `backend/app/utils/*.py` |
| `backend/app/services/**/*.py` | Tests (docstring already describes them) |
| `backend/app/models/**/*.py` | Single-purpose helpers under 30 lines |
| `backend/app/api/**/*.py` | Auto-generated files (Alembic migrations) |
| `backend/app/schemas/**/*.py` | `__init__.py` unless it re-exports |
| `backend/app/workers/**/*.py` | |
| `backend/app/{auth,config,db,deps,main}.py` | |
| `frontend/src/components/**/*.tsx` over 50 lines | shadcn/ui primitives in `components/ui/` |
| `frontend/src/features/**/*.{ts,tsx}` | Type-only files under 30 lines |
| `frontend/src/hooks/**/*.ts` | |
| `frontend/src/lib/api/**/*.ts` | |

## Sub-domains for a service with one coarse marker

If a service registers only one top-level marker (for example a standalone document-processing service marked `docintel`), define finer sub-domains for headers so a file is still triaged in 7 lines. A worked split for a document-intelligence service:

| Sub-domain | Covers |
|---|---|
| `ingest` | capture, upload, normalise, storage, queue |
| `extract` | OCR and LLM extraction engines |
| `index` | chunking, embeddings, RAG indexer |
| `retrieval` | RAG read path |
| `linking` | entity resolution and matching |
| `process` | end-to-end orchestration and workers |
| `review` | manual review API |
| `events` | event emission |
| `cost` | cost and token tracking |
| `platform` | auth, config, db, deps, main, models, schemas, health |

If a file straddles two sub-domains, pick the one that owns the file's primary write path.
