/** Render owner-approved catalog content without hardcoded product descriptions. */
export function consumerCopy(product:{id?:string;name:string;customerDescription?:string;publicDetailsApproved?:boolean}) {
  const approved=product.publicDetailsApproved && typeof product.customerDescription==="string" ? product.customerDescription.trim() : "";
  if(approved) return approved;
  return `Explore ${product.name}. Confirm the current specifications, compatibility and availability before ordering.`;
}
export function requiresSafetyReview(product:{id?:string;name?:string;safetyReviewApproved?:boolean}) {
  return (product.id==="mouth-tape-sleep-strips" || /mouth tape|mouth-tape/i.test(product.name || "")) && product.safetyReviewApproved!==true;
}
