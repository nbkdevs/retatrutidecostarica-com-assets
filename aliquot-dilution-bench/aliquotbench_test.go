package aliquotbench

import "testing"

func TestPlanAliquot(t *testing.T) {
	plan, err := PlanAliquot(20, 2, 500, 1000)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if plan.DilutionFactor != 20 || plan.StockTransferUl != 50 || plan.MaxAliquots != 40 {
		t.Fatalf("unexpected plan: %+v", plan)
	}
}
