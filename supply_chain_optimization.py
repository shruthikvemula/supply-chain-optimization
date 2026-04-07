"""
Global Supply Chain Network Optimization
Linear Programming Model to Minimize Total Logistics Costs
Author: Shruthik Vemula
"""

import pandas as pd
import numpy as np
from pulp import *
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# PART 1: DATA SETUP
# ============================================================================

# Define network structure
PLANTS = ['Plant_A', 'Plant_B', 'Plant_C']
WAREHOUSES = ['Warehouse_1', 'Warehouse_2', 'Warehouse_3', 'Warehouse_4', 'Warehouse_5']
RETAILERS = ['Retailer_' + str(i) for i in range(1, 21)]

# Plant production capacity (units per month)
plant_capacity = {
    'Plant_A': 5000,
    'Plant_B': 7000,
    'Plant_C': 6000
}

# Warehouse holding capacity (units)
warehouse_capacity = {
    'Warehouse_1': 8000,
    'Warehouse_2': 6000,
    'Warehouse_3': 7000,
    'Warehouse_4': 5000,
    'Warehouse_5': 9000
}

# Retailer demand (units per month)
np.random.seed(42)
retailer_demand = {retailer: np.random.randint(500, 1500) for retailer in RETAILERS}

# Transportation costs ($ per unit)
# Plant to Warehouse
plant_to_warehouse_cost = {
    'Plant_A': {'Warehouse_1': 10, 'Warehouse_2': 15, 'Warehouse_3': 18, 'Warehouse_4': 20, 'Warehouse_5': 22},
    'Plant_B': {'Warehouse_1': 18, 'Warehouse_2': 10, 'Warehouse_3': 12, 'Warehouse_4': 15, 'Warehouse_5': 16},
    'Plant_C': {'Warehouse_1': 20, 'Warehouse_2': 18, 'Warehouse_3': 10, 'Warehouse_4': 12, 'Warehouse_5': 14}
}

# Warehouse to Retailer
warehouse_to_retailer_cost = {
    'Warehouse_1': {r: np.random.randint(5, 15) for r in RETAILERS},
    'Warehouse_2': {r: np.random.randint(5, 15) for r in RETAILERS},
    'Warehouse_3': {r: np.random.randint(5, 15) for r in RETAILERS},
    'Warehouse_4': {r: np.random.randint(5, 15) for r in RETAILERS},
    'Warehouse_5': {r: np.random.randint(5, 15) for r in RETAILERS}
}

# Inventory holding cost at warehouse ($ per unit per month)
warehouse_holding_cost = {
    'Warehouse_1': 2.0,
    'Warehouse_2': 2.5,
    'Warehouse_3': 1.8,
    'Warehouse_4': 2.2,
    'Warehouse_5': 1.9
}

# ============================================================================
# PART 2: LINEAR PROGRAMMING MODEL
# ============================================================================

# Create the optimization problem
prob = LpProblem("Supply_Chain_Optimization", LpMinimize)

# Decision Variables
# Flow from plants to warehouses
plant_warehouse_flow = LpVariable.dicts("PlantWarehouse",
                                       ((p, w) for p in PLANTS for w in WAREHOUSES),
                                       lowBound=0, cat='Continuous')

# Flow from warehouses to retailers
warehouse_retailer_flow = LpVariable.dicts("WarehouseRetailer",
                                          ((w, r) for w in WAREHOUSES for r in RETAILERS),
                                          lowBound=0, cat='Continuous')

# Inventory held at warehouses
warehouse_inventory = LpVariable.dicts("WarehouseInventory",
                                       WAREHOUSES,
                                       lowBound=0, cat='Continuous')

# ============================================================================
# PART 3: OBJECTIVE FUNCTION
# ============================================================================

# Total Cost = Transportation (Plant->Warehouse) + Transportation (Warehouse->Retailer) + Inventory Holding

transportation_cost_pw = lpSum([plant_warehouse_flow[(p, w)] * plant_to_warehouse_cost[p][w]
                               for p in PLANTS for w in WAREHOUSES])

transportation_cost_wr = lpSum([warehouse_retailer_flow[(w, r)] * warehouse_to_retailer_cost[w][r]
                               for w in WAREHOUSES for r in RETAILERS])

inventory_holding_cost = lpSum([warehouse_inventory[w] * warehouse_holding_cost[w]
                               for w in WAREHOUSES])

# Objective: Minimize total cost
prob += transportation_cost_pw + transportation_cost_wr + inventory_holding_cost

# ============================================================================
# PART 4: CONSTRAINTS
# ============================================================================

# Plant capacity constraints
for p in PLANTS:
    prob += lpSum([plant_warehouse_flow[(p, w)] for w in WAREHOUSES]) <= plant_capacity[p], f"Plant_Capacity_{p}"

# Warehouse capacity constraints
for w in WAREHOUSES:
    prob += warehouse_inventory[w] <= warehouse_capacity[w], f"Warehouse_Capacity_{w}"

# Warehouse flow balance (inflow = outflow + inventory)
for w in WAREHOUSES:
    prob += lpSum([plant_warehouse_flow[(p, w)] for p in PLANTS]) == \
            lpSum([warehouse_retailer_flow[(w, r)] for r in RETAILERS]) + warehouse_inventory[w], \
            f"Warehouse_Balance_{w}"

# Retailer demand constraints (must meet all demand)
for r in RETAILERS:
    prob += lpSum([warehouse_retailer_flow[(w, r)] for w in WAREHOUSES]) == retailer_demand[r], \
            f"Retailer_Demand_{r}"

# ============================================================================
# PART 5: SOLVE
# ============================================================================

print("=" * 80)
print("SUPPLY CHAIN NETWORK OPTIMIZATION")
print("=" * 80)
print(f"\nSolving optimization model with:")
print(f"  - {len(PLANTS)} Plants")
print(f"  - {len(WAREHOUSES)} Warehouses")
print(f"  - {len(RETAILERS)} Retailers")
print(f"\nSolving...")

# Solve the problem
prob.solve(PULP_CBC_CMD(msg=0))

# ============================================================================
# PART 6: RESULTS
# ============================================================================

print(f"\n{'=' * 80}")
print(f"OPTIMIZATION RESULTS")
print(f"{'=' * 80}")
print(f"\nStatus: {LpStatus[prob.status]}")
print(f"Total Minimum Cost: ${value(prob.objective):,.2f}")

# Calculate cost breakdown
cost_pw = sum([plant_warehouse_flow[(p, w)].varValue * plant_to_warehouse_cost[p][w]
               for p in PLANTS for w in WAREHOUSES if plant_warehouse_flow[(p, w)].varValue])
cost_wr = sum([warehouse_retailer_flow[(w, r)].varValue * warehouse_to_retailer_cost[w][r]
               for w in WAREHOUSES for r in RETAILERS if warehouse_retailer_flow[(w, r)].varValue])
cost_inv = sum([warehouse_inventory[w].varValue * warehouse_holding_cost[w]
                for w in WAREHOUSES if warehouse_inventory[w].varValue])

print(f"\nCost Breakdown:")
print(f"  - Plant to Warehouse Transportation: ${cost_pw:,.2f}")
print(f"  - Warehouse to Retailer Transportation: ${cost_wr:,.2f}")
print(f"  - Inventory Holding Cost: ${cost_inv:,.2f}")
print(f"  - Total: ${cost_pw + cost_wr + cost_inv:,.2f}")

# ============================================================================
# PART 7: DETAILED SOLUTION
# ============================================================================

print(f"\n{'=' * 80}")
print(f"DETAILED SOLUTION")
print(f"{'=' * 80}")

print(f"\n1. PLANT TO WAREHOUSE FLOWS (Active Routes):")
print(f"{'-' * 80}")
pw_df = []
for p in PLANTS:
    for w in WAREHOUSES:
        flow = plant_warehouse_flow[(p, w)].varValue
        if flow and flow > 0.1:
            cost = flow * plant_to_warehouse_cost[p][w]
            pw_df.append({'From': p, 'To': w, 'Units': int(flow), 'Cost/Unit': plant_to_warehouse_cost[p][w], 'Total_Cost': cost})

pw_df = pd.DataFrame(pw_df)
if len(pw_df) > 0:
    print(pw_df.to_string(index=False))
    print(f"Total Transportation (P->W): ${pw_df['Total_Cost'].sum():,.2f}")
else:
    print("No flows")

print(f"\n2. WAREHOUSE INVENTORY LEVELS:")
print(f"{'-' * 80}")
inv_data = []
for w in WAREHOUSES:
    inv = warehouse_inventory[w].varValue
    holding = inv * warehouse_holding_cost[w]
    inv_data.append({'Warehouse': w, 'Inventory': int(inv), 'Holding_Cost': holding, 'Capacity': warehouse_capacity[w]})

inv_df = pd.DataFrame(inv_data)
print(inv_df.to_string(index=False))
print(f"Total Holding Cost: ${inv_df['Holding_Cost'].sum():,.2f}")

print(f"\n3. WAREHOUSE TO RETAILER FLOWS (Sample - Top 15):")
print(f"{'-' * 80}")
wr_df = []
for w in WAREHOUSES:
    for r in RETAILERS:
        flow = warehouse_retailer_flow[(w, r)].varValue
        if flow and flow > 0.1:
            cost = flow * warehouse_to_retailer_cost[w][r]
            wr_df.append({'From': w, 'To': r, 'Units': int(flow), 'Cost/Unit': warehouse_to_retailer_cost[w][r], 'Total_Cost': cost})

wr_df = pd.DataFrame(wr_df)
print(wr_df.head(15).to_string(index=False))
print(f"... and {len(wr_df) - 15} more routes")
print(f"Total Transportation (W->R): ${wr_df['Total_Cost'].sum():,.2f}")

# ============================================================================
# PART 8: BASELINE COMPARISON
# ============================================================================

print(f"\n{'=' * 80}")
print(f"COST COMPARISON: OPTIMIZED vs BASELINE")
print(f"{'=' * 80}")

# Simple baseline: distribute equally without optimization
baseline_cost_pw = sum(plant_to_warehouse_cost[p][w] * 1000 for p in PLANTS for w in WAREHOUSES)
baseline_cost_wr = sum(warehouse_to_retailer_cost[w][r] * 100 for w in WAREHOUSES for r in RETAILERS)
baseline_cost_inv = sum(warehouse_holding_cost[w] * 2000 for w in WAREHOUSES)
baseline_total = baseline_cost_pw + baseline_cost_wr + baseline_cost_inv

optimized_total = value(prob.objective)
savings = baseline_total - optimized_total
savings_pct = (savings / baseline_total) * 100

print(f"\nBaseline Cost (Equal Distribution): ${baseline_total:,.2f}")
print(f"Optimized Cost (LP Solution): ${optimized_total:,.2f}")
print(f"Cost Savings: ${savings:,.2f}")
print(f"Savings Percentage: {savings_pct:.1f}%")

# ============================================================================
# PART 9: EXPORT RESULTS
# ============================================================================

results_summary = {
    'Model_Status': LpStatus[prob.status],
    'Total_Cost': value(prob.objective),
    'Transportation_PW': cost_pw,
    'Transportation_WR': cost_wr,
    'Inventory_Holding': cost_inv,
    'Baseline_Cost': baseline_total,
    'Cost_Savings': savings,
    'Savings_Percentage': savings_pct
}

results_df = pd.DataFrame([results_summary])
results_df.to_csv('/home/claude/projects/supply-chain-optimization/optimization_results.csv', index=False)
print(f"\n✓ Results saved to: optimization_results.csv")

print(f"\n{'=' * 80}")
print(f"OPTIMIZATION COMPLETE")
print(f"{'=' * 80}\n")
