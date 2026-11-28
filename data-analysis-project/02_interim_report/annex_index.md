# 2차 중간보고서 별첨 자료

김종은 · 2026년 11월 28일

메인 보고서는 PDF 8쪽으로 구성하고, 상세 결과와 재현 자료는 이 별첨으로 분리했다. 핵심 질문·방법·결과·검증·한계는 [중간보고서 본문](02_interim_report.md)에 포함했다. 아래 링크는 이 파일의 위치를 기준으로 한다.

## 1. 데이터 출처와 변수 정의

| 자료 | 확인할 내용 |
|---|---|
| [원자료 출처·수집 기록](../data/source_manifest.json) | Mendeley Data V4, 파일 URL, CC BY 4.0, 원본 체크섬 |
| [최초 데이터 확인 결과](../docs/data_feasibility.json) | 행·열 수, 상태값, 결측, ID·연도 중복 |
| [변수 정의](../docs/variable_specification.md) | 계약·고객·지역·보험금 비용 변수와 분석 단위 |
| [원자료 다운로드·점검 코드](../docs/check_source_data.py) | 출처 확인, 다운로드, 원본 체크섬·구조 검사 |
| [1차 기획서](../01_proposal/01_proposal.md) | 기획 당시 질문과 확보 계획 |

보험 원자료는 [Mendeley Data](https://doi.org/10.17632/386vmj2tbk.4)에서 별도로 확보한다. 개별 보험 기록·식별자·예측값과 로컬 캐시는 공개 별첨에 포함하지 않는다. 한 행은 계약 전체가 아니라 계약에 속한 피보험 관계의 연간 기록이다.

## 2. 데이터 품질과 EDA

| 자료 | 확인할 내용 |
|---|---|
| [EDA 보고서](../02_data-eda/02_eda_report.md) | 데이터 구성, 초기 관찰과 한계 |
| [연간 분석 대상](../02_data-eda/cohorts.csv) | 기준연도·결과연도, 대상 수, 미확인 제외, 이탈 수 |
| [변수별 결측](../02_data-eda/variable_quality.csv) | 사용 변수의 결측 수·비율 |
| [집단별 이탈 집계](../02_data-eda/grouped_lapse.csv) | 나이·성별·가입 기간·상품·채널·지역 등의 분모와 이탈 비율 |
| [보험금 비용 비율](../02_data-eda/claims_ratios.csv) | 유지·이탈 집단별 보험료·보험금 비용 합계와 비율 |
| [본문 EDA 그래프](images/eda_lapse.png) | 가입 기간·연령대별 2019년 이탈 비율 |

비용 비율은 집단의 보험금 비용 합계를 보험료 합계로 나눈 값이다. 실제 이익이나 CSM을 의미하지 않는다. 서로 다른 변수로 구분한 집단의 대상 수를 다시 합산하지 않는다.

## 3. 연간 알고리즘·변수 구성 비교

| 자료 | 확인할 내용 |
|---|---|
| [비교 결과 설명](../03_analysis-modeling/algorithm_feature_comparison.md) | 알고리즘 3종과 M0·M1·M2 비교 |
| [상세 성능표](../03_analysis-modeling/metrics.csv) | 개발 구간과 이후 연도 평가의 AP·ROC-AUC |
| [AP 비교표](../03_analysis-modeling/ap_matrix.csv) / [ROC-AUC 비교표](../03_analysis-modeling/roc_auc_matrix.csv) | 동일 평가 대상의 알고리즘별 수치 |
| [분할·설정 점검](../03_analysis-modeling/comparison_audit.json) | 동일 분할·대상, 모델 설정, 기존 평가 결과 확인 여부 |
| [분석 결과 기록](../03_analysis-modeling/analysis_results.json) | 상태·날짜 점검, 결과 및 탐색적 불확실성 확인 |
| [분석 실행 코드](../docs/run_revised_analysis.py) | 연도 간 연결, 전처리, 집계, 모델 학습·평가, 재표집 |

본 보고서는 M0·M1·M2 결과를 사용한다. 지역 지표의 시점과 이미 확인한 평가 기간의 재사용 때문에 결과는 사후 연구용·탐색적 비교로 해석한다.

## 4. ECB 정책금리 추가 분석

| 자료 | 확인할 내용 |
|---|---|
| [정책금리 분석 결과](../03_analysis-modeling/policy-rate/policy_rate_results.md) | 월별 구성, 금리 추가 전후 결과와 해석 |
| [ECB 일별 원자료](../03_analysis-modeling/policy-rate/ecb_daily_source.csv) | 공식 예금금리, 연율 %, 2016~2019년 |
| [월초 금리 연결표](../03_analysis-modeling/policy-rate/ecb_month_start.csv) | 월초에 적용 중인 금리와 원천 관측일 |
| [월별 분석 대상](../03_analysis-modeling/policy-rate/monthly_cohorts.csv) | 월별 유지 대상 수, 종료 수, 금리 |
| [금리 추가 전후 AP](../03_analysis-modeling/policy-rate/comparison.csv) | M2와 M3_ECB의 같은 2019년 평가 대상 비교 |
| [상세 성능](../03_analysis-modeling/policy-rate/metrics.csv) / [월별 성능](../03_analysis-modeling/policy-rate/metrics_by_month.csv) | AP·ROC-AUC·Brier 및 평가 범위 |
| [Baseline](../03_analysis-modeling/policy-rate/baselines.csv) | 상수 예측과 달력 월만 사용한 기준 |
| [금리 값 변경 진단](../03_analysis-modeling/policy-rate/rate_sensitivity_check.csv) | 동일한 학습 완료 모델에서 평가 금리만 바꾼 예측 차이 |
| [자동 검증표](../03_analysis-modeling/policy-rate/validation.csv) | 원본·대상·금리 시점·진단 및 기존 M2 재현 확인 |
| [실행 기록](../03_analysis-modeling/policy-rate/audit.json) / [실험 계획](../03_analysis-modeling/policy-rate/experiment_protocol.json) | 환경, 출처 체크섬, 학습·평가 조건과 고정 설정 |
| [실행 코드](../docs/run_policy_rate_analysis.py) | 금리 수집·연결, 패널 구성, 학습·평가, 검증표 저장 |
| [본문 금리 그래프](images/ecb_rate.png) | 2018~2019년 월초 적용 금리 |

2019년 9월 18일 인하를 9월 1일 예측에 미리 반영하지 않는다. 학습기간인 2018년의 금리는 한 값이므로 금리 변화의 예측 가치를 학습할 수 없는 조건이다. 추가 전후 성능 차이와 금리 값 변화에 대한 모델 반응을 구분한다. 연간 AP와 월별 AP도 직접 비교하지 않는다.

기존 [IBEX 월별 분석](../03_analysis-modeling/monthly/monthly_results.md)은 이력으로 보존한다. 이번 보고서의 정책금리 결과는 별도로 실행했으며, 기존 IBEX 결과를 금리 결과로 재사용하지 않았다.

## 5. 실행 및 재현 방법

Python 3.12 환경에서 `data-analysis-project` 폴더를 실행 위치로 사용한다. [필요 패키지](../requirements.txt)를 설치한 뒤 다음 순서로 실행한다.

```bash
python -m pip install -r requirements.txt
python docs/check_source_data.py
python docs/run_revised_analysis.py
python docs/run_policy_rate_analysis.py
```

첫 번째 점검 코드는 공개 원자료를 내려받고 원본을 검증한다. 연간 분석 코드는 검증 캐시와 집계·평가 결과를 생성한다. 정책금리 코드는 ECB 자료를 확보하고 금리 비교·진단·검증 결과를 저장한다. 과거 M2 재현 검증에는 저장소에 보존된 [기존 월별 성능표](../03_analysis-modeling/monthly/metrics.csv)를 사용한다. 모델 학습에는 시간이 걸리며, 새 실행의 패키지 버전과 [기존 실행 환경](../03_analysis-modeling/policy-rate/audit.json)을 함께 확인한다.

실행 성공만으로 분석 완료를 판단하지 않는다. 대상 수·이탈 수, 금리 연결 시점, 금리 고유값, M2 재현과 자동 검증표를 확인한다. 검증 실패 시 원인을 확인하고 결과를 수정한다.

## 6. LLM 활용과 남은 한계

[LLM 활용 기록](../docs/ai_usage.md)과 [중간보고서 7~8절](02_interim_report.md)에 활용·검증 과정과 후속 계획을 정리했다. LLM은 코드·설명 검토를 보조했으며, 수치는 실제 실행 결과와 대조했다.

지역 지표는 개인 소득·학력이 아니다. 일부 지역 지표와 보험금 비용의 당시 이용 가능 시점, 단일 보험사·짧은 기간, 관계별 반복 관측과 연말 종료 집중을 고려해야 한다. 현재 결과는 이탈 원인·금리의 인과 효과·실제 방어 효과·국내 생명보험의 운영 성능을 입증하지 않는다.
