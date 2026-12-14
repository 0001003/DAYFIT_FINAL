import unittest,json,os
from unittest.mock import patch
import pandas as pd
import v7_engine as e

def raw(**kw):
    return dict(dict(city='서울',district='성북구',budget=20000,people=2,scope='total',budget_kind='admission',date='2026-12-15',start='10:00',end='17:00',count=2,keywords=['박물관'],exclude=[],preferences=[],needs=[],intent='plan'),**kw)

def goal(**kw): return e.interpret('요청',ask=lambda _:raw(**kw))
def selector(p):return {'tool':json.loads(p.split('허용:')[-1])[0]}

class TestV7(unittest.TestCase):
    def test_data_real_records(self):
        x=e.load_catalog();self.assertEqual(len(x),89);self.assertEqual(x.source.nunique(),19);self.assertFalse(x.name.str.contains('가상 식당').any())
    def test_missing_fee_not_free(self):
        x=e.load_catalog();self.assertTrue(x[x.category.eq('관광지')].fee_num.isna().all())
    def test_natural_parse_and_prior(self):
        seen=[];g=e.interpret('예산을 3만원으로 변경',previous=goal(),ask=lambda p:(seen.append(p) or raw(budget=30000)));self.assertEqual(g['budget'],30000);self.assertIn('이전 조건',seen[0]);self.assertEqual(g['city'],'서울')
    def test_missing_info(self):self.assertTrue(goal(people=None,scope='unknown',date=None)['needs'])
    def test_mask(self):
        self.assertNotIn('sample@example.com',e.scrub('sample@example.com'));self.assertNotIn('010-1234-5678',e.scrub('010-1234-5678'))
    def test_plan_budget(self):
        with patch.object(e,'tour_search',return_value=[]):r=e.run(goal(),ask=selector)
        self.assertTrue(r['complete']);self.assertEqual(len(r['plan']),2);self.assertEqual(r['cost'],sum(x['cost'] for x in r['plan']));self.assertLessEqual(r['cost'],20000);self.assertTrue(all(x['city']=='서울' and x['district']=='성북구' for x in r['plan']))
    def test_no_price_no_plan(self):
        with patch.object(e,'tour_search',return_value=[]):r=e.run(goal(city='부산',district=''),ask=selector)
        self.assertEqual(r['plan'],[])
    def test_excluded(self):
        with patch.object(e,'tour_search',return_value=[]):r=e.run(goal(exclude=['박물관','미술관','관광지']),ask=selector)
        self.assertEqual(r['plan'],[])
    def test_invalid_tool(self):
        with patch.object(e,'tour_search',return_value=[]):r=e.run(goal(),ask=lambda _: {'tool':'delete_files'})
        self.assertTrue(any(x[0]=='차단' for x in r['log']));self.assertIn('미실행',r['mode'])
    def test_tour_search_mock(self):
        item={'contentid':'MOCK1','title':'테스트 장소','addr1':'부산광역시 중구','mapx':'129','mapy':'35','contenttypeid':'12'}
        with patch.object(e,'api_items',return_value=[item]) as f:
            result=e.tour_search(goal(city='부산',district='',keywords=['바다'],intent='discover'))
        self.assertEqual(result[0]['id'],'tour-MOCK1');self.assertTrue(pd.isna(result[0]['fee_num']));self.assertEqual(f.call_args.args[0],'searchKeyword2')
    def test_api_failure_visible(self):
        with patch.object(e,'tour_search',side_effect=RuntimeError('private dummy secret')):r=e.run(goal(),ask=selector)
        self.assertFalse(r['complete']);self.assertNotIn('private dummy secret',str(r['log']));self.assertIn('조회 실패',r['mode'])
    def test_source_match(self):
        g=goal();ev=e.retrieve_evidence(g);self.assertTrue(ev);self.assertTrue(all('성북구' in x['source'] for x in ev))
    def test_public_queries(self):
        g=goal(keywords=['국립중앙박물관','sample@example.com','01012345678']);self.assertEqual(e.public_search_terms(g),['국립중앙박물관'])

if __name__=='__main__':unittest.main(verbosity=2)
