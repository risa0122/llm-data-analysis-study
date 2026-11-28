"""월초 적용 ECB 예금금리 추가 검증. 원본/ID별 결과는 공개하지 않는다.
실행: python docs/run_policy_rate_analysis.py
"""
from pathlib import Path
import json, hashlib, platform
import requests
import numpy as np
import pandas as pd
import sklearn, xgboost
from sklearn.metrics import average_precision_score, roc_auc_score, brier_score_loss
from run_revised_analysis import build_model, CONTRACT, PERSONAL, REGION, PARAMETERS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'03_analysis-modeling/policy-rate'
SOURCE='https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?startPeriod=2016-03-01&endPeriod=2019-12-31&format=csvdata'
RATE='ecb_deposit_rate_pct'
MONTHS=[f'month_{m:02d}' for m in range(1,13)]
SETS={'M2':CONTRACT+PERSONAL+REGION+['cost_claims_year']+MONTHS,
      'M3_ECB':CONTRACT+PERSONAL+REGION+['cost_claims_year']+MONTHS+[RATE]}
def scores(y,p):
    return {'n':len(y),'events':int(np.sum(y)),'AP':float(average_precision_score(y,p)),
            'ROC_AUC':float(roc_auc_score(y,p)),'Brier':float(brier_score_loss(y,p))}

def regenerate_validation(result_dir=OUT, previous_metrics_path=None):
    """저장 결과를 대조해 검증표를 재생성한다. 모델을 재학습하지 않는다."""
    result_dir=Path(result_dir)
    if previous_metrics_path is None:
        previous_metrics_path=ROOT/'03_analysis-modeling/monthly/metrics.csv'
    previous=pd.read_csv(previous_metrics_path)
    current=pd.read_csv(result_dir/'metrics.csv')
    checks=[]
    for algo in PARAMETERS:
        old=previous.loc[previous.algorithm.eq(algo)&previous.features.eq('M2')&previous.scope.eq('all_2019')]
        new=current.loc[current.algorithm.eq(algo)&current.features.eq('M2')&current.scope.eq('all_2019')]
        assert len(old)==len(new)==1, f'{algo}: M2 평가 행이 하나여야 함'
        delta=abs(float(old.AP.iloc[0])-float(new.AP.iloc[0]))
        checks.append({'check':f'{algo} M2 matches previous AP','value':delta,
                       'status':'PASS' if delta<1e-10 else 'FAIL'})
    audit=json.loads((result_dir/'audit.json').read_text())
    checks.extend({'check':key,'value':value,'status':'PASS' if value is True else 'FAIL'}
                  for key,value in audit['validation_checks'].items())
    validation=pd.DataFrame(checks)
    validation.to_csv(result_dir/'validation.csv',index=False)
    assert validation.status.eq('PASS').all(), '검증 실패: validation.csv 확인 필요'
    return validation

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    protocol={'date':'2026-11-28','source':SOURCE,'feature':RATE,'unit':'percent_per_annum',
      'observation_time':'month start; rate effective on or before month start',
      'train':'2018 monthly outcomes with 2017 insurance features',
      'evaluation':'2019 monthly outcomes with 2018 insurance features',
      'previous_2019_results_seen':True,'purpose':'exploratory extension, not untouched final test',
      'parameters':PARAMETERS,'feature_sets':SETS,'tuning':'none; preserve existing fixed parameters',
      'expected_training_rate_unique':1,'diagnostic':'for each fitted M3, hold all other features fixed and replace test rate by -0.4; compare probabilities',
      'interpretation_rule':'constant training rate cannot support learning a rate effect; added-column fit differences are not evidence of rate value'}
    (OUT/'experiment_protocol.json').write_text(json.dumps(protocol,ensure_ascii=False,indent=2)+'\n')
    manifest=json.loads((ROOT/'data/source_manifest.json').read_text())
    for f in manifest['files']:
        assert hashlib.sha256((ROOT/'data/raw'/f['filename']).read_bytes()).hexdigest()==f['sha256']
    cache=ROOT/'data/raw/revised_verified_cache.pkl'
    receipt=json.loads((ROOT/'data/raw/revised_verified_cache.json').read_text())
    assert receipt['cache_sha256']==hashlib.sha256(cache.read_bytes()).hexdigest()
    assert receipt['source_sha256']==manifest['files'][0]['sha256']
    frame=pd.read_pickle(cache); frame.columns=frame.columns.str.strip()
    assert not frame.duplicated(['ID','period']).any()
    source_file=OUT/'ecb_daily_source.csv'
    if not source_file.exists():
        r=requests.get(SOURCE,timeout=90);r.raise_for_status();source_file.write_bytes(r.content)
    rates=pd.read_csv(source_file)
    daily=rates[['TIME_PERIOD','OBS_VALUE']].rename(columns={'TIME_PERIOD':'source_date','OBS_VALUE':RATE})
    daily['source_date']=pd.to_datetime(daily.source_date)
    daily=daily.sort_values('source_date')
    assert daily.source_date.is_unique
    assert daily[RATE].notna().all()
    months=pd.DataFrame({'month_start':pd.date_range('2018-01-01','2019-12-01',freq='MS')})
    link=pd.merge_asof(months,daily,left_on='month_start',right_on='source_date',direction='backward')
    assert link[RATE].notna().all() and link.source_date.le(link.month_start).all()
    assert link.loc[link.month_start.eq('2019-09-01'),RATE].iloc[0]==-.4
    assert link.loc[link.month_start.eq('2019-10-01'),RATE].iloc[0]==-.5
    link.to_csv(OUT/'ecb_month_start.csv',index=False)
    lookup=link.set_index('month_start')[RATE]
    panels=[];cohorts=[]
    for year in [2018,2019]:
        origin=frame.loc[frame.period.eq(year-1)&frame.lapse.eq(2)].copy()
        later=frame.loc[frame.period.eq(year),['ID','lapse','date_lapse_insured']].rename(columns={'lapse':'outcome_status','date_lapse_insured':'outcome_end'})
        cohort=origin.merge(later,on='ID',how='left',validate='one_to_one')
        unknown=int(cohort.outcome_status.isna().sum());cohort=cohort.loc[cohort.outcome_status.notna()].copy()
        event=cohort.outcome_status.isin([1,3]); dates=pd.to_datetime(cohort.outcome_end)
        assert dates[event].notna().all() and dates[event].dt.year.eq(year).all()
        cohort['event_date']=dates.where(event)
        for m in range(1,13):
            start=pd.Timestamp(year,m,1);end=start+pd.offsets.MonthEnd(0)
            active=cohort.event_date.isna()|cohort.event_date.ge(start)
            part=cohort.loc[active,['ID','ID_policy','period']+CONTRACT+PERSONAL+REGION+['cost_claims_year','event_date']].copy()
            part['target']=part.event_date.between(start,end).astype('int8')
            part['month']=pd.Period(start,freq='M');part['calendar_month']=m
            for j in range(1,13):part[f'month_{j:02d}']=int(m==j)
            part[RATE]=lookup.loc[start]
            assert (part.period<year).all()
            panels.append(part.drop(columns='event_date'))
        cohorts.append({'outcome_year':year,'baseline_n':len(origin),'observed_n':len(cohort),'unknown_n':unknown,'events':int(event.sum())})
    panel=pd.concat(panels,ignore_index=True)
    assert not panel.duplicated(['ID','month']).any()
    assert panel.groupby(['period','ID']).target.sum().le(1).all()
    for c in cohorts:assert panel.loc[panel.period.eq(c['outcome_year']-1),'target'].sum()==c['events']
    monthly=panel.groupby('month').agg(at_risk=('target','size'),events=('target','sum'),rate=(RATE,'first')).reset_index()
    monthly['lapse_rate']=monthly.events/monthly.at_risk
    monthly.to_csv(OUT/'monthly_cohorts.csv',index=False)
    train=panel.loc[panel.period.eq(2017)].reset_index(drop=True)
    test=panel.loc[panel.period.eq(2018)].reset_index(drop=True)
    assert train.month.max()<test.month.min()
    assert train[RATE].nunique()==1 and test[RATE].nunique()==2
    # 기존 집계와의 일치를 확인하고 개인별 데이터는 출력하지 않는다.
    prior=pd.read_csv(ROOT/'03_analysis-modeling/monthly/monthly_cohorts.csv')
    assert prior[['at_risk','events']].equals(monthly[['at_risk','events']])
    out=[];by_month=[];diagnostics=[]
    for algo in PARAMETERS:
        pred={}
        for name,cols in SETS.items():
            print('FIT',algo,name,flush=True)
            model=build_model(cols,algo);model.fit(train[cols],train.target)
            p=model.predict_proba(test[cols])[:,1];pred[name]=p
            for scope,mask in [('all_2019',np.ones(len(test),dtype=bool)),('Jan_Nov_2019',test.calendar_month.ne(12).to_numpy())]:
                out.append({'algorithm':algo,'features':name,'scope':scope,**scores(test.loc[mask,'target'],p[mask])})
            for mo,idx in test.groupby('month').groups.items():
                by_month.append({'algorithm':algo,'features':name,'month':str(mo),**scores(test.loc[idx,'target'],p[idx])})
            if name=='M3_ECB':
                altered=test[cols].copy();altered[RATE]=train[RATE].iloc[0]
                fixed=model.predict_proba(altered)[:,1]
                delta=float(np.max(np.abs(p-fixed)))
                diagnostics.append({'algorithm':algo,'training_rate_unique':1,'test_rate_unique':2,
                     'counterfactual_max_probability_delta':delta,
                     'M3_vs_M2_max_probability_delta':float(np.max(np.abs(p-pred['M2'])))})
                assert delta<1e-12,'Unexpected sensitivity to constant training feature'
            pd.DataFrame(out).to_csv(OUT/'metrics.csv',index=False)
            pd.DataFrame(by_month).to_csv(OUT/'metrics_by_month.csv',index=False)
    pd.DataFrame(diagnostics).to_csv(OUT/'rate_sensitivity_check.csv',index=False)
    base=[]
    for name,p in [('constant',np.full(len(test),train.target.mean())),('calendar_only',test.calendar_month.map(train.groupby('calendar_month').target.mean()).to_numpy())]:
        base.append({'baseline':name,**scores(test.target,p)})
    pd.DataFrame(base).to_csv(OUT/'baselines.csv',index=False)
    result=pd.DataFrame(out);pivot=result.query("scope=='all_2019'").pivot(index='algorithm',columns='features',values='AP')
    pivot['AP_delta']=pivot.M3_ECB-pivot.M2;pivot.to_csv(OUT/'comparison.csv')
    audit={'date':'2026-11-28','python':platform.python_version(),'pandas':pd.__version__,'sklearn':sklearn.__version__,'xgboost':xgboost.__version__,
      'source':SOURCE,'source_sha256':hashlib.sha256(source_file.read_bytes()).hexdigest(),
      'train_rows':len(train),'test_rows':len(test),'train_months':12,'test_months':12,'train_rate_unique':1,'test_rate_unique':2,
      'cohorts':cohorts,'validation_checks':{'source_hashes':True,'unique_id_month':True,'annual_events_reconciled':True,'prior_monthly_counts_match':True,'rate_not_future':True,'same_populations':True,'rate_counterfactual_invariant':True},
      'limitation':'constant training policy rate; no learnable rate response; same 2019 outcomes already inspected; retrospective regional attributes'}
    (OUT/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    validation=regenerate_validation()
    print(f'Validation: {len(validation)}개 모두 PASS',flush=True)
    print(pivot.to_string(),flush=True);print(pd.DataFrame(diagnostics).to_string(),flush=True)
if __name__=='__main__':main()
