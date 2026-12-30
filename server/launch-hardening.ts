/** Parse an explicit fractional tax rate, including zero, and reject implicit/invalid values. */
export function explicitTaxRate(value: string | undefined): number | null {
  if (value === undefined || !/^\d+(?:\.\d+)?$/.test(value.trim())) return null;
  const result = Number(value);
  return Number.isFinite(result) && result >= 0 && result <= 1 ? result : null;
}
export function safeUploadLimit(value: string | undefined): string {
  const match = value?.trim().match(/^(\d+)mb$/i);
  if (!match) return "8mb";
  const size = Number(match[1]);
  return size >= 1 && size <= 16 ? `${size}mb` : "8mb";
}
export function shortageHold(order: { inventoryState?: unknown }): boolean {
  return order.inventoryState === "shortage-review";
}
export const shortageMessage = "Paid order has a stock shortage. Do not fulfill: verify payment, reconcile with the customer and process any required refund through the Stripe dashboard.";
