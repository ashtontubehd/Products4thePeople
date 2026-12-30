import test from "node:test";
import assert from "node:assert/strict";
import { consumerCopy,requiresSafetyReview } from "../src/lib/catalogCopy.ts";
test("generic catalog rendering uses current record, not hardcoded SKU copy",()=>{
 assert.match(consumerCopy({id:"sample-product",name:"Example product"}),/Example product/);
 assert.doesNotMatch(consumerCopy({id:"sample-product",name:"Replacement product"}),/Example product/);
});
test("unapproved research copy never overrides conservative product copy",()=>{
 assert.doesNotMatch(consumerCopy({id:"led-face-mask",name:"LED Face Mask",customerDescription:"unverified cure"}),/cure/);
 assert.equal(consumerCopy({id:"led-face-mask",name:"LED Face Mask",customerDescription:"Owner reviewed specification",publicDetailsApproved:true}),"Owner reviewed specification");
 assert.doesNotMatch(consumerCopy({id:"ceramic-wax-spray",name:"Changed product"}),/vehicle paint/);
});
test("higher-risk mouth tape held until safety review",()=>{
 assert.equal(requiresSafetyReview({id:"mouth-tape-sleep-strips",name:"Mouth Tape Sleep Strips"}),true);
 assert.equal(requiresSafetyReview({id:"another-id",name:"Mouth Tape Sleep Strips"}),true);
 assert.equal(requiresSafetyReview({id:"mouth-tape-sleep-strips",safetyReviewApproved:true}),false);
 assert.equal(requiresSafetyReview({id:"dog-water-bottle",name:"Dog Water Bottle"}),false);
});
