# V7 시작본 검증 기록
2026-12-14 / 실제 CSV 89행 기반.
- Python 문법 검사: app.py, v7_engine.py 통과.
- unittest: 13개 통과. 네트워크·LLM은 모의 응답을 사용했다. 아래는 출력 기록.
- 실제 TourAPI/Gemini 및 Streamlit 화면 렌더링은 사용자 계정/배포 환경에서 별도 검증 필요.

```
test_api_failure_visible (test_v7.TestV7.test_api_failure_visible) ... ok
test_data_real_records (test_v7.TestV7.test_data_real_records) ... ok
test_excluded (test_v7.TestV7.test_excluded) ... ok
test_invalid_tool (test_v7.TestV7.test_invalid_tool) ... ok
test_mask (test_v7.TestV7.test_mask) ... ok
test_missing_fee_not_free (test_v7.TestV7.test_missing_fee_not_free) ... ok
test_missing_info (test_v7.TestV7.test_missing_info) ... ok
test_natural_parse_and_prior (test_v7.TestV7.test_natural_parse_and_prior) ... ok
test_no_price_no_plan (test_v7.TestV7.test_no_price_no_plan) ... ok
test_plan_budget (test_v7.TestV7.test_plan_budget) ... ok
test_public_queries (test_v7.TestV7.test_public_queries) ... ok
test_source_match (test_v7.TestV7.test_source_match) ... ok
test_tour_search_mock (test_v7.TestV7.test_tour_search_mock) ... ok

----------------------------------------------------------------------
Ran 13 tests in 0.167s

OK

```
