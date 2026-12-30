import test from 'node:test';
import assert from 'node:assert/strict';
import { explicitTaxRate, safeUploadLimit, shortageHold } from '../server/launch-hardening.ts';
test('checkout tax requires explicit fractional rate, permits zero', () => {
  for(const value of [undefined, '', ' ', 'NaN', '-0.01', '6', 'Infinity', '1e-2']) assert.equal(explicitTaxRate(value), null);
  assert.equal(explicitTaxRate('0'), 0);
  assert.equal(explicitTaxRate('0.06'), 0.06);
});
test('upload limit defaults small and cannot be raised above sixteen MB', () => {
  for(const value of [undefined, '', '150mb', '500GB', '0mb']) assert.equal(safeUploadLimit(value),'8mb');
  assert.equal(safeUploadLimit('12mb'),'12mb');
});
test('shortage orders remain on manual hold',()=>{
  assert.equal(shortageHold({inventoryState:'shortage-review'}),true);
  assert.equal(shortageHold({inventoryState:'settled'}),false);
});
