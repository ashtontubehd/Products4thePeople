import copy, unittest
from validate import validate

def good():
    p={"minimum_contribution_margin":.35,"return_allowance_rate":.05,"payment_fee_rate":.029,"payment_fee_fixed":.30,"fees_verified":True,"ad_cost_per_order":2,"evidence_max_age_hours":24,"launch_approval":True,"checkout_tested":True,"secure_server_checkout_verified":True,"inventory_and_webhooks_tested":True,"shipping_returns_tax_approved":True,"fulfillment_and_support_tested":True}
    x={"id":"fixture-1","name":"Example only","status":"Draft","supplier_url":"https://example.com/item","selected_variant":"Black, 1 pc","sku_quantity":1,"variant_verified":True,"available_units":50,"repeat_order_quantity_allowed":True,"checked_at":"2026-12-30T19:00:00+00:00","evidence_note":"Fixture only","price_basis":"repeat_quote","repeat_unit_cost":6.36,"ordinary_repeat_price_verified":True,"supplier_shipping":0,"shipping_verified":True,"destination":"US","supplier_delivery_window":"7–14 days","delivery_verified":True,"other_landed_costs":0,"all_landed_costs_verified":True,"retail_price":14.99,"customer_shipping_charge":0,"customer_charge_verified":True,"competitor_delivered_price":16,"competitor_url":"https://example.org/product","competitor_comparable_verified":True,"gallery":[{"url":f"https://example.com/{role}.webp","role":role,"loads":True} for role in ("hero","detail","lifestyle","feature")],"gallery_matches_exact_variant":True,"gallery_rights_and_labeling_verified":True,"truthful_copy_and_safety_verified":True,"fulfillment_verified":True}
    return {"as_of":"2026-12-30T20:00:00+00:00","policy":p,"products":[x]}

class Tests(unittest.TestCase):
    def test_ready_never_publishes(self):
        result=validate(good());self.assertEqual(result["ready_for_owner_review"],1);self.assertFalse(result["can_auto_publish"]);self.assertAlmostEqual(result["products"][0]["economics"]["contribution_before_ads"],7.15,places=2)
    def assert_hold(self, field, value):
        a=good();a["products"][0][field]=value;self.assertEqual(validate(a)["hold"],1)
    def test_welcome(self): self.assert_hold("price_basis","welcome_offer")
    def test_crossed_out(self): self.assert_hold("price_basis","list_price_only")
    def test_repeat_unknown(self): self.assert_hold("ordinary_repeat_price_verified",False)
    def test_one_per_customer(self): self.assert_hold("repeat_order_quantity_allowed",False)
    def test_unknown_ship(self): self.assert_hold("supplier_shipping",None)
    def test_shipping_not_verified(self): self.assert_hold("shipping_verified",False)
    def test_no_stock(self): self.assert_hold("available_units",0)
    def test_old_evidence(self):self.assert_hold("checked_at","2026-12-25T19:00:00+00:00")
    def test_gallery_mismatch(self): self.assert_hold("gallery_matches_exact_variant",False)
    def test_missing_media(self): self.assert_hold("gallery",[])
    def test_no_margin(self): self.assert_hold("repeat_unit_cost",13.25)
    def test_no_owner_approval(self):
        a=good();a["policy"]["launch_approval"]=False;self.assertEqual(validate(a)["hold"],1)
    def test_checkout_block(self):
        a=good();a["policy"]["checkout_tested"]=False;self.assertEqual(validate(a)["hold"],1)
    def test_active_risk(self):
        a=good();a["products"][0].update(status="Active",available_units=0);self.assertEqual(validate(a)["active_risk"],1)
    def test_fee_not_verified(self):
        a=good();a["policy"]["fees_verified"]=False;self.assertEqual(validate(a)["hold"],1)
    def test_duplicate(self):
        a=good();a["products"].append(copy.deepcopy(a["products"][0]));self.assertEqual(validate(a)["hold"],1)
if __name__=="__main__":unittest.main()
