/** Identify legacy concept paths for truthful labeling, without any product-specific data. */
export function isCatalogIllustration(url: string): boolean {
  return /(?:^|\/)(?:catalog-illustrations|draft-concepts)\/[a-z0-9-]+\.webp(?:$|[?#])/.test(url);
}
