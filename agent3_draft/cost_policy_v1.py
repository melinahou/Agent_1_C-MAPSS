# Agent 3 — C-MAPSS cost optimization (extracted research draft)
# Source: Agent_1_C_MAPSS_draft(2).ipynb
# NOT standalone: legacy Agent 1 variables are required for optimization,
# policy serialization and evaluation. Adapt to the new output contract
# and normalized conformal intervals before running on the revised pipeline.
import numpy as np
import pandas as pd
import json
import matplotlib.pyplot as plt
from IPython.display import display

# 8.1.1 — Illustrative cost assumptions
PLANNED_COST, FAILURE_COST, UNUSED_COST = 1., 10., 0.02
LEAD_TIME = 5
SAFETY_MARGINS = [0,5,10,15,20,30]


# ============================================================
# PART 10 — Cost-Sensitive Decision Optimization
# ============================================================

# --- 10.1.1 Maintenance Decision & Cost Functions ------------

# For a snapshot with lower RUL bound L, schedule intervention after
# max(lead time, floor(L − margin)) cycles. Flag urgent review when L −
# margin is no greater than lead time. Failure is charged if intervention is
# at or after true failure; otherwise planned cost plus unused-life cost
# applies. This is a one-decision simulation, not a dynamic maintenance
# policy. To avoid tuning on calibration outcomes, choose the safety margin
# using validation endpoints and a **validation-only proxy** radius (engine-
# max residual quantile); then apply the frozen margin with the actual
# calibration radius. The proxy uses the same validation engines for scoring
# and margin selection, so costs are exploratory.

# --- Maintenance Decision & Cost Functions ------------------

def maintenance_delay(lower, margin):
    return np.maximum(LEAD_TIME, np.floor(np.asarray(lower)-margin)).astype(int)

# --- Maintenance Cost ------------------------------------

def maintenance_cost(y, delay):
    return np.where(delay>=y, FAILURE_COST, PLANNED_COST+UNUSED_COST*np.maximum(y-delay,0))

print('Section 10.1.1: COMPLETED')


# --- 10.2.1 Validation-Based Safety Margin Optimization ------

# --- Validation-Based Safety Margin Optimization ------------

val_pred = predict_rul(selected_model,X_val,selected_deep)
proxy_scores = pd.DataFrame({'Unit':meta_val.Unit.to_numpy(),'Error':np.abs(y_val-val_pred)}).groupby('Unit').Error.max()
proxy_rank = int(np.ceil((len(proxy_scores)+1)*(1-ALPHA)))
proxy_q = float(np.sort(proxy_scores)[proxy_rank-1])
val_ep_pred = predict_rul(selected_model,X_val_endpoint,selected_deep)
proxy_lower = np.maximum(0,val_ep_pred-proxy_q)
cost_search = pd.DataFrame([{'Margin':m,'Mean_Cost':float(maintenance_cost(y_val_endpoint,maintenance_delay(proxy_lower,m)).mean())} for m in SAFETY_MARGINS]).sort_values(['Mean_Cost','Margin'])
selected_margin = int(cost_search.iloc[0].Margin)
display(cost_search)

print('Section 10.2.1: COMPLETED')


# --- 10.3.1 Final Policy Configuration & Freeze --------------

# --- Final Policy Configuration & Freeze --------------------

policy = {'dataset':DATASET_ID,'candidate':selected_name,'deep':selected_deep,'model_file':model_file.name,
          'model_sha256':frozen_hash,'scaler_sha256':sha256(FREEZE_DIR/'scaler.joblib'),
          'features':FEATURE_COLS,'columns':COLUMN_NAMES,'window':WINDOW_SIZE,'alpha':ALPHA,'qhat':qhat,
          'margin':selected_margin,'lead_time':LEAD_TIME,'planned_cost':PLANNED_COST,
          'failure_cost':FAILURE_COST,'unused_cost':UNUSED_COST}
(FREEZE_DIR/'policy.json').write_text(json.dumps(policy,indent=2))
policy_hash = sha256(FREEZE_DIR/'policy.json')
print('Frozen policy:',policy)

print('Section 10.3.1: COMPLETED')


# 11.1.1 — Cost evaluation only (requires Agent 1 test predictions)
# Run only after freezing the policy; do not retune on test data.
delay=maintenance_delay(lo,selected_margin)
test_results=test_results.assign(Predicted_RUL=test_pred,Lower=lo,Upper=hi,Delay=delay,
    Maintenance_Cycle=test_results.End_Cycle+delay,Urgent=(lo-selected_margin<=LEAD_TIME),
    Cost=maintenance_cost(y_test_endpoint,delay),Failure=(delay>=y_test_endpoint))
final_metrics={'Mean_Cost':float(test_results.Cost.mean()),'Failure_Rate':float(test_results.Failure.mean())}
display(pd.DataFrame([final_metrics]).round(4))
# Prespecified comparison policies, evaluated without retuning.
comparison=pd.DataFrame([{'Policy':name,'Mean_Cost':float(maintenance_cost(y_test_endpoint,d).mean()),'Failure_Rate':float(np.mean(d>=y_test_endpoint))} for name,d in [('Lower-bound policy',delay),('Point prediction',maintenance_delay(test_pred,0)),('Earliest feasible',np.full(len(delay),LEAD_TIME))]])
display(comparison)



# 11.3.1 — Cost-only bootstrap (extracted from mixed metrics)
rng=np.random.default_rng(RANDOM_STATE)
boot=[]
for _ in range(2000):
    i=rng.integers(0,len(test_results),len(test_results))
    boot.append({'Mean_Cost':float(test_results.Cost.to_numpy()[i].mean())})
bootstrap_cost_ci=pd.DataFrame(boot).quantile([.025,.975]).T
bootstrap_cost_ci.columns=['CI_2.5%','CI_97.5%']
display(bootstrap_cost_ci.round(4))


# --- 12.3.1 Maintenance Cost Visualization -------------------

# --- Maintenance Cost Visualization -------------------------

fig,ax=plt.subplots(figsize=(6,4))
ax.bar(comparison.Policy,comparison.Mean_Cost); ax.tick_params(axis='x',rotation=15)
ax.set(ylabel='Mean cost (illustrative units)',title='Official test: maintenance policies')
save_figure(fig,'final_policy_cost'); plt.show(); plt.close(fig)

print('Section 12.3.1: COMPLETED')


# 13.2.1 — Maintenance-only deployment logic, extracted into a function.
def maintenance_recommendation(lower, end_cycle, p):
    delay=max(p['lead_time'],int(np.floor(lower-p['margin'])))
    return {'delay':delay,'maintenance_cycle':int(end_cycle)+delay,
            'urgent':bool(lower-p['margin']<=p['lead_time'])}

# 14.1.1 / 14.2.1 — Legacy reference decision checks.
# Uses validation predictions and the old constant-radius conformal method.
for i in range(min(5,len(meta_val_endpoint))):
    row=meta_val_endpoint.iloc[i]
    lower=max(0.,float(val_ep_pred[i])-qhat)
    d=int(maintenance_delay([lower],selected_margin)[0])
    expected={'delay':d,'maintenance_cycle':int(row.End_Cycle)+d,
              'urgent':bool(lower-selected_margin<=LEAD_TIME)}
    assert maintenance_recommendation(lower,row.End_Cycle,policy)==expected

# 15.1.1 — Cost artifact export (requires legacy RESULT_DIR / FREEZE_DIR)
RESULT_DIR.mkdir(exist_ok=True)
for name,table in [('cost_search',cost_search),('policy_comparison',comparison),('bootstrap_cost_ci',bootstrap_cost_ci)]:
    table.to_csv(RESULT_DIR/f'{name}.csv',index=(name=='bootstrap_cost_ci'))
test_results[['Unit','End_Cycle','Actual_RUL','Predicted_RUL','Lower','Upper','Delay','Maintenance_Cycle','Urgent','Cost','Failure']].to_csv(RESULT_DIR/'maintenance_test_predictions.csv',index=False)
(RESULT_DIR/'cost_metrics.json').write_text(json.dumps({k:final_metrics[k] for k in ['Mean_Cost','Failure_Rate']},indent=2))
(RESULT_DIR/'policy.json').write_text(json.dumps(policy,indent=2))

# Scientific limitations (Part 16):
# Costs, lead time and margins are illustrative, not industrial estimates.
# Validation proxy radius may differ from calibrated radius.
# One-shot policy does not model repeated decisions, downtime or resources.

