# GAD Book Shop - Requirements and Risk-Based Test Design

## Scope and baseline

- Application: GAD v2.9.0
- Upstream revision: 4de3bb9742ebe4c332d1b3f43c0e97d06e2ed08b
- Requirements: /book-shop/business-requirements.html
- API specification: OpenAPI 3.0.1, specification version 1.3.3
- Requirement groups: 20
- Declared priorities: 10 high, 5 medium, 5 low
- Status: Initial test design; business-rule tests not yet executed.

Evidence sources:

- Published application requirements.
- Observed API reference data.
- Manual browser and network exploration.
- Read-only Codex source investigation.
- Implementation findings require runtime verification.

Observed implementation is not automatically the test oracle.

## Requirements review

| ID | Requirement | Clarification needed |
|---|---|---|
| RA-001 | REQ-002 | Payment format, whitespace, expiry and uniqueness |
| RA-002 | REQ-006/012/017 | Overlapping staff responsibilities |
| RA-003 | REQ-015 | Complete role and permission mapping |
| RA-004 | REQ-012/017 | Admin overrides and same-state transitions |
| RA-005 | REQ-018 | Cost formulas and monetary rounding |
| RA-006 | REQ-001 | Exact search and sorting semantics |
| RA-007 | REQ-004/011 | Coupon combination, expiry and usage |
| RA-008 | REQ-017/018 | Low declared priority versus high business risk |
| RA-009 | REQ-011 | Definition of an active order |
| RA-010 | REQ-004/005 | Stock reservation and concurrent ordering |
| RA-011 | REQ-006/020 | Coordinator statistics permissions |
| RA-012 | REQ-007 | Editor and coordinator catalog permissions |
| RA-013 | REQ-011 | Cancellation of an empty order |

## Risk assessment

Risk score = impact multiplied by likelihood.

Both dimensions use an ordinal scale from 1 to 5.
Scores are provisional engineering estimates, not measured
failure probabilities.

- High: 15-25
- Medium: 6-14
- Low: 1-5

| Risk | Impact | Likelihood | Score |
|---|---:|---:|---:|
| Cross-account access or modification | 5 | 4 | 20 |
| Incorrect order total | 5 | 4 | 20 |
| Incorrect account balance | 5 | 4 | 20 |
| Invalid status transition | 5 | 4 | 20 |
| Duplicate refund or restock | 5 | 4 | 20 |
| Multiple active orders | 4 | 4 | 16 |
| Incorrect inventory quantity | 4 | 4 | 16 |
| Incorrect coupon calculation | 4 | 3 | 12 |
| Incorrect search results | 3 | 4 | 12 |
| Incorrect personal collections | 2 | 3 | 6 |
| Incorrect avatar display | 1 | 3 | 3 |

## Requirements traceability

All entries represent planned coverage, not passing tests.

| Requirement | Scenario group | Preferred layer |
|---|---|---|
| REQ-001 | CAT - Catalog and search | UI/API |
| REQ-002 | PAY - Payment and account | API/UI |
| REQ-003 | COL - Personal collections | API/UI |
| REQ-004 | ORD/CPN/INV - Cart, coupons, stock | API |
| REQ-005 | INV - Inventory management | API |
| REQ-006 | STA/AUTH - Staff processing | API/UI |
| REQ-007 | CAT/AUTH - Catalog management | API |
| REQ-008 | STAT - Analytics | API/UI |
| REQ-009 | REV - Reviews and ratings | API/UI |
| REQ-010 | NAV - Role-based navigation | UI |
| REQ-011 | ORD/STA - Customer order lifecycle | API/E2E |
| REQ-012 | STA/AUTH - Administrative orders | API |
| REQ-013 | PAY - Payment transaction history | API/data |
| REQ-014 | TEAM/AUTH - Team permissions | API |
| REQ-015 | AUTH - Authentication and ownership | API/UI |
| REQ-016 | PAY - Payment filtering | UI/API |
| REQ-017 | STA - Status transitions | API |
| REQ-018 | COST/CPN - Monetary calculations | API/UI |
| REQ-019 | TEAM - Team profiles | UI |
| REQ-020 | STAT - Statistics dashboard | API/UI |

## Order state transition model

Configured transitions obtained from the order-status API:

| State | ID | Configured next states |
|---|---:|---|
| New | 1 | Sent, Cancelled |
| Sent | 5 | Pending |
| Pending | 10 | Returned, Delivered |
| Cancelled | 20 | None |
| Returned | 30 | None |
| Delivered | 40 | Completed |
| Completed | 99 | None |

Seven states produce 49 ordered state pairs:

- Six configured transitions.
- Thirty-six unconfigured distinct-state transitions.
- Seven same-state transitions.

Test the configured model independently for each applicable role.
Do not assume that administrative overrides are authorized by
the business requirements.

Same-state behavior and admin override policy require clarification.

## Decision table - Customer order creation

Assumes a valid customer account with otherwise sufficient permissions.

| Condition | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| Authenticated | No | Yes | Yes | Yes |
| Book Shop account exists | N/A | No | Yes | Yes |
| Active order exists | N/A | N/A | Yes | No |
| Allow creation | No | No | No | Yes |

Implementation considers only new orders active.
The intended definition of active remains unresolved.

## Role and authorization model

Observed role IDs are ordinary identifiers, not bitmask flags.

| ID | Role |
|---:|---|
| 1 | admin |
| 2 | reader |
| 4 | editor |
| 8 | author |
| 16 | delivery-coordinator |

Test authorization using:

- Anonymous user.
- Authenticated user without a Book Shop account.
- Authorized customer owning the resource.
- Authenticated customer not owning the resource.
- Editor.
- Author.
- Delivery coordinator.
- Administrator.

Role-based UI visibility is not proof of server-side authorization.

## Equivalence partitions and boundary values

Payment validation:

- Card number lengths: 19, 20, 21.
- CVV lengths: 4, 5, 6.
- Empty, missing, alphabetic and non-string values.
- Leading zeros and whitespace normalization.
- Expired, same-day and future expiry.
- Duplicate cards within and across accounts.

The specified valid lengths are 20 and 5 digits.
Other validation policies require clarification.

Implementation-derived boundaries for characterization:

| Field | Representative values |
|---|---|
| Top-up amount in minor units | 99, 100, 101, 99999, 100000, 100001 |
| Inventory quantity | -1, 0, 1, 99998, 99999, 100000 |
| Shipping book count | 0, 1, 4, 5, 7, 8 |
| Available funds | total - 1, total, total + 1 |
| Available stock | 0, 1, 2 |

Implementation-derived limits must not become normative assertions
without an established requirement.

Use synthetic payment data exclusively.

## Priority test scenarios

All scenarios are planned and unexecuted.

| ID | Requirements | Scenario | Test oracle |
|---|---|---|---|
| AUTH-001 | 015 | Guest accesses protected operation | Rejected |
| AUTH-002 | 015 | Authenticated user without shop account | Rejected |
| AUTH-003 | 011/015 | Customer reads another customer's order | Ownership enforced |
| AUTH-004 | 011/015 | Customer updates another customer's order | Rejected; unchanged state |
| AUTH-005 | 005/006/007/015 | Role-specific staff operation | Approved permission policy |
| ORD-001 | 011 | Create first and second active order | One active order |
| ORD-002 | 011 | Send empty order as customer and staff | Clarify staff contract |
| ORD-003 | 011/013 | Send with insufficient or exact funds | Validated payment conditions |
| ORD-004 | 011/013 | Staff processes customer order | Correct account attribution |
| ORD-005 | 011/012 | Repeat cancellation or return | No duplicate financial effects |
| STA-001 | 012/017 | All six configured transitions | Correct next state |
| STA-002 | 012/017 | Invalid distinct-state transitions | Approved workflow policy |
| STA-003 | 012/017 | Same-state updates | Clarify idempotency policy |
| STA-004 | 012/017 | Unknown status ID | Valid status references |
| STA-005 | 012/017 | Transition history | Required history maintained |
| PAY-001 | 002 | Card and CVV boundary lengths | Published numeric lengths |
| PAY-002 | 002/013 | Top-up amount boundaries | Approved amount limits |
| PAY-003 | 013 | Payment history and balance | Consistent transaction values |
| INV-001 | 005 | Quantity boundaries and invalid formats | Approved input constraints |
| INV-002 | 004/005 | Stock exhausted after cart addition | No invalid stock deduction |
| INV-003 | 004/005 | Two customers compete for final item | No overselling |
| INV-004 | 004/005 | Item soft-deleted before submission | No invalid fulfillment |
| CPN-001 | 004/011 | Unknown, expired and duplicate coupons | Approved coupon rules |
| CPN-002 | 004/011 | Usage limit boundaries | Approved usage policy |
| COST-001 | 018 | Shipping and discount boundaries | Approved formula |
| COST-002 | 018 | Fractional minor units | Approved rounding policy |
| COST-003 | 011/018 | UI total versus API total | Consistent presentation |
| CAT-001 | 001 | Search and open a book | Correct catalog-to-detail flow |
| NAV-001 | 010/015 | Guest and staff navigation | Authorized menu visibility |

## Transactional integrity

Capture relevant state before and after each mutating operation:

- Order status and order items.
- Account balances.
- Inventory quantities.
- Payment history.
- Purchased book collections.
- Coupon usage counters.

Rejected operations must not introduce unintended side effects.
Successful operations must update the intended account and resources.

Use independent observations where practical rather than relying
only on the mutation response.

## Source-supported defect hypotheses

These are not confirmed runtime defects.

| ID | Hypothesis | Related scenarios |
|---|---|---|
| GAD-007 | Cross-account order read | AUTH-003 |
| GAD-008 | Cross-account order modification | AUTH-004 |
| GAD-009 | Incorrect account attribution | ORD-004 |
| GAD-010 | Duplicate refund or restock | ORD-005 |
| GAD-011 | Insufficient stock accepted | INV-002/003 |
| GAD-012 | Staff sends empty order | ORD-002 |
| GAD-013 | Unknown administrative status accepted | STA-004 |
| GAD-014 | Server/UI monetary discrepancy | COST-002/003 |
| GAD-015 | Inconsistent coupon usage enforcement | CPN-002 |
| GAD-016 | Missing transition history | STA-005 |

Source investigation reported by Codex:

- endpoints/book-shop/book-shop-orders-endpoint.helpers.js
- endpoints/book-shop/book-shop-manage-endpoint.helpers.js
- endpoints/book-shop/book-shop-accounts-endpoint.helpers.js
- endpoints/book-shop/book-shop-account-payment-cards-endpoint.helpers.js
- endpoints/book-shop/book-shop-order-stats-endpoint.helpers.js
- helpers/book-shop.helpers.js
- helpers/db-operations/db-book-shop.operations.js
- helpers/compare.helpers.js
- public/book-shop/js/orders-manage.js
- public/book-shop/js/book-common.js
- db/db.json

Source findings have not been independently reproduced at runtime.

## Automation strategy

1. Establish isolated and reproducible application state.
2. Implement authentication and controlled test accounts.
3. Prioritize ownership and authorization scenarios.
4. Test transaction integrity and invalid-operation side effects.
5. Parameterize validation and state transition scenarios.
6. Add representative Playwright business workflows.
7. Extend coverage with analytics and lower-risk UI functionality.

Avoid duplicating all API scenarios through the UI.

Existing framework regression tests must remain independent
of GAD availability.

## Limitations

- Authenticated business operations remain unverified.
- No order, inventory or payment mutations have been tested.
- Exact business permission and rounding policies remain unresolved.
- This document provides initial traceability and test design,
  not exhaustive coverage or an executed test report.
- Regression baseline of 2040 tests carried forward without rerun.
