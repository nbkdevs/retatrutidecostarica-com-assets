// Package aliquotbench provides analytical laboratory stock concentration,
// working aliquot volume, and serial dilution calculations.
//
// For laboratory research use only. Not medical advice.
// Reference: https://retatrutidecostarica.com/
package aliquotbench

import (
	"errors"
	"math"
)

// StockResult holds the calculated stock concentration for a lyophilized vial.
type StockResult struct {
	VialMg       float64
	SolventMl    float64
	StockMgPerMl float64
	StockUgPerMl float64
}

// AliquotPlan describes how to prepare a working aliquot from stock.
type AliquotPlan struct {
	Stock           StockResult
	TargetUgPerMl   float64
	AliquotVolumeUl float64
	DilutionFactor  float64
	StockTransferUl float64
	DiluentUl       float64
	MaxAliquots     int
}

func roundTo(v float64, places int) float64 {
	p := math.Pow(10, float64(places))
	return math.Round(v*p) / p
}

// CalculateStock computes stock concentration from lyophilized mass (mg) and solvent volume (mL).
func CalculateStock(vialMg, solventMl float64) (StockResult, error) {
	if vialMg <= 0 || solventMl <= 0 {
		return StockResult{}, errors.New("vialMg and solventMl must be positive")
	}
	mgPerMl := vialMg / solventMl
	return StockResult{
		VialMg:       roundTo(vialMg, 4),
		SolventMl:    roundTo(solventMl, 4),
		StockMgPerMl: roundTo(mgPerMl, 4),
		StockUgPerMl: roundTo(mgPerMl*1000, 2),
	}, nil
}

// PlanAliquot computes transfer and diluent volumes for a target working concentration.
func PlanAliquot(vialMg, solventMl, targetUgPerMl, aliquotVolumeUl float64) (AliquotPlan, error) {
	stock, err := CalculateStock(vialMg, solventMl)
	if err != nil {
		return AliquotPlan{}, err
	}
	if targetUgPerMl <= 0 || aliquotVolumeUl <= 0 {
		return AliquotPlan{}, errors.New("targetUgPerMl and aliquotVolumeUl must be positive")
	}
	if targetUgPerMl > stock.StockUgPerMl {
		return AliquotPlan{}, errors.New("targetUgPerMl exceeds stock concentration")
	}
	df := stock.StockUgPerMl / targetUgPerMl
	transfer := aliquotVolumeUl / df
	diluent := aliquotVolumeUl - transfer
	maxAliquots := int(math.Floor((solventMl * 1000) / transfer))
	return AliquotPlan{
		Stock:           stock,
		TargetUgPerMl:   roundTo(targetUgPerMl, 2),
		AliquotVolumeUl: roundTo(aliquotVolumeUl, 2),
		DilutionFactor:  roundTo(df, 4),
		StockTransferUl: roundTo(transfer, 2),
		DiluentUl:       roundTo(diluent, 2),
		MaxAliquots:     maxAliquots,
	}, nil
}
