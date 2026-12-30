# Evidence checklist and data contract

Save a fresh JSON file with a snapshot timestamp and a `products` array. One record per exact sellable SKU (including separate color/size choices where applicable). Use `null` for missing numbers and false for unverified checks. Source URLs must be real and evidence notes specific; retain screenshots/quotes with the checked date, selected variant and destination. Do not put credentials or customer details in evidence.

```json
{
  "as_of": "2026-12-30T20:00:00+00:00",
  "policy": {
    "minimum_contribution_margin": 0.35,
    "return_allowance_rate": 0.05,
    "payment_fee_rate": 0.029,
    "payment_fee_fixed": 0.30,
    "fees_verified": false,
    "ad_cost_per_order": null,
    "evidence_max_age_hours": 24,
    "launch_approval": false,
    "checkout_tested": false,
    "secure_server_checkout_verified": false,
    "inventory_and_webhooks_tested": false,
    "shipping_returns_tax_approved": false,
    "fulfillment_and_support_tested": false
  },
  "products": [{
    "id": "existing-stable-id",
    "name": "Exact product name",
    "status": "Draft",
    "supplier_url": "https://example.com/item",
    "selected_variant": "Black, one piece",
    "sku_quantity": 1,
    "variant_verified": false,
    "available_units": null,
    "repeat_order_quantity_allowed": false,
    "checked_at": "2026-12-30T20:00:00+00:00",
    "evidence_note": "Example placeholder; not evidence.",
    "price_basis": "unknown",
    "repeat_unit_cost": null,
    "ordinary_repeat_price_verified": false,
    "supplier_shipping": null,
    "shipping_verified": false,
    "destination": "US, owner-selected destination",
    "supplier_delivery_window": null,
    "delivery_verified": false,
    "other_landed_costs": null,
    "all_landed_costs_verified": false,
    "retail_price": null,
    "customer_shipping_charge": null,
    "customer_charge_verified": false,
    "competitor_delivered_price": null,
    "competitor_url": null,
    "competitor_comparable_verified": false,
    "gallery": [],
    "gallery_matches_exact_variant": false,
    "gallery_rights_and_labeling_verified": false,
    "truthful_copy_and_safety_verified": false,
    "fulfillment_verified": false
  }]
}
```

Each gallery record: `{"url":"https://.../file.webp","loads":true,"role":"hero"}`; required distinct roles hero/detail/lifestyle/feature. `price_basis` is `repeat_quote` or `regular_repeat_listing` ONLY after verifying it is the actual price repeat customers will pay; otherwise use `welcome_offer`, `temporary_sale`, `list_price_only`, `quantity_limited` or `unknown` and leave `ordinary_repeat_price_verified` false. A normal-looking page price alone is not evidence that destination-specific repeat checkout price is guaranteed. If a genuine repeat-order quote is needed, seek explicit authorization before any interactive checkout. Never place paid order.

Payment fee rate and fixed fee must be verified for account/current payment method, with realistic return allowance. The supplied defaults are scenario assumptions (not proof). Customer shipping charge is what shopper ACTUALLY pays, not supplier shipping. Price comparison requires equivalent unit counts/model/size and real delivered price; document context and date. The validator is deterministic and cannot verify the underlying world or authenticity of proof; an agent must inspect sources and exact photos, and revalidate before activation. READY_FOR_OWNER_REVIEW never publishes; global owner and checkout gates must be confirmed. No automatic production access or external writes are implemented.

Example: $14.99 delivered, $6.36 repeat item cost, $0 confirmed supplier shipping, $0 other verified costs, 2.9% + $0.30 payment fee, 5% return allowance yields $7.15 contribution (47.7%) before ads. At $13.25 item cost, same calculation yields $0.26 (1.7%). If repeat price is unclear, show both scenarios but HOLD regardless of apparent margin.
