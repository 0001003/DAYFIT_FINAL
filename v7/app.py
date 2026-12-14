import base64, os, html
from pathlib import Path
import pandas as pd
import streamlit as st
import v7_engine as e

st.set_page_config(page_title='DAYFIT | 당신의 하루',page_icon='✳',layout='wide',initial_sidebar_state='collapsed')
ROOT=Path(__file__).resolve().parent
# Secrets stay server-side. Never display values or raw exception text.
for key in ('GEMINI_API_KEY','GEMINI_MODEL','TOUR_API_KEY'):
    if not os.getenv(key):
        try:
            value=st.secrets.get(key)
            if value:os.environ[key]=str(value)
        except Exception:pass
st.markdown('''<style>
:root {--ink:#18332b;--muted:#64746a;--cream:#f5f3ec;}
.stApp {background:#f5f3ec;color:#18332b;}
[data-testid="stHeader"] {background:#f5f3ec;}
[data-testid="stMainBlockContainer"] {max-width:1200px;padding:2rem 2.4rem 4rem;}
.stMarkdown,.stCaption,p,label, [data-testid="stWidgetLabel"] {color:#18332b;}
[data-testid="stCaptionContainer"] p {color:#526259;}
.hero{min-height:370px;background-size:cover;background-position:center;border-radius:2px;padding:35px 44px;display:flex;flex-direction:column;justify-content:space-between;color:#fff;box-shadow:0 8px 30px #17342712;}
.hero h1{font-family:Georgia,'Noto Serif KR',serif;font-weight:400;font-size:clamp(32px,5.4vw,70px);line-height:1.22;letter-spacing:-.045em;color:white;margin:18px 0 10px;}
.hero p{color:#fff;max-width:530px;font-size:15px;margin:4px 0;}
.brand{font-family:Georgia,serif;letter-spacing:-.06em;font-weight:700;font-size:32px;}
.eyebrow{font-size:11px;letter-spacing:.15em;font-weight:700;color:#536c5e;margin:26px 0 2px;}
[data-testid="stTextArea"] textarea{background:white!important;color:#18332b!important;border-radius:3px;min-height:118px;}
.stButton button{border-radius:3px;min-height:44px;}
.stButton button[kind="primary"]{background:#254e3e;color:white;border-color:#254e3e;}
[data-testid="stMetric"]{background:#fff;border:1px solid #d7ddd4;padding:14px 18px;border-radius:3px;}
[data-testid="stMetricValue"]{color:#18332b;}
@media(max-width:650px){[data-testid="stMainBlockContainer"]{padding:1rem;} .hero{padding:25px;min-height:330px;}}
</style>''',unsafe_allow_html=True)
for k,v in {'goal':None,'result':None,'example':'','epoch':0,'last_error':None}.items():
    if k not in st.session_state:st.session_state[k]=v

def hero():
    city=(st.session_state.goal or {}).get('city') or '서울'
    filename={'서울':'seoul','부산':'busan','대전':'daejeon'}[city]
    uri=base64.b64encode((ROOT/'assets'/f'{filename}.webp').read_bytes()).decode()
    st.markdown(f'''<div class="hero" style="background-image:linear-gradient(90deg,rgba(14,38,28,.81),rgba(14,38,28,.13)),url(data:image/webp;base64,{uri})"><div class="brand">DAYFIT.</div><div><p>나만의 여행을 설계하는 AI · V7</p><h1>당신은 어떤 하루를<br>보내고 싶나요?</h1><p>정해진 선택지 없이, 당신의 취향과 상황을 이야기해 주세요.</p></div><p style="font-size:11px">AI 생성 도시 풍경 · 실제 촬영 사진이 아닙니다</p></div>''',unsafe_allow_html=True)
hero()
st.markdown('<div class="eyebrow">01 / 여행의 시작</div>',unsafe_allow_html=True)
st.subheader('어떤 여행을 원하시나요?')
st.caption('서울·부산·대전 탐색 지원. 서울은 지자체 관람료 자료를 추가 활용합니다.')
examples=['서울에서 혼자 전시를 보고 싶어. 입장료 2만 원 이내로 평일 10시부터 5시까지.','부산에서 바다와 해산물 맛집을 찾고 싶어.','대전에서 과학이나 문화 체험을 할 만한 곳을 알려 줘.']
def pick(x):st.session_state['request_text']=x
for col,example in zip(st.columns(3),examples):
    col.button(example,on_click=pick,args=(example,),use_container_width=True)
with st.form('request_form'):
    request=st.text_area('여행에 대해 자유롭게 작성하거나 이전 조건을 수정해 주세요.',key='request_text',placeholder='예: 다음 주 화요일 서울에서 친구와 둘이 미술관을 보고 싶어. 입장료는 둘이 합쳐 3만 원 이하로, 오후 1시부터 6시까지.')
    consent=st.checkbox('여행 요청을 Gemini에 전달하는 데 동의합니다. 개인정보는 입력하지 않습니다.',value=False)
    st.caption('이메일·전화번호·일부 인증정보 형식은 사전에 마스킹하지만 모든 개인정보를 식별할 수는 없습니다. 이름·학번·상세 개인주소·건강정보·API 키 등은 입력하지 마세요. 외부 AI의 자체 보관 정책은 별도로 적용됩니다.')
    submit=st.form_submit_button('나의 여행 요청 이해하기 →',type='primary',use_container_width=True)
if submit:
    if not consent:st.warning('외부 AI 전달 동의를 먼저 확인해 주세요.')
    elif not request.strip():st.warning('여행 요청을 입력해 주세요.')
    elif not os.getenv('GEMINI_API_KEY') or not os.getenv('GEMINI_MODEL'):st.error('관리자 설정에서 Gemini 환경 변수가 필요합니다.')
    else:
        st.session_state.result=None
        with st.spinner('여행의 목적과 필요한 조건을 해석하고 있어요…'):
            try:
                st.session_state.goal=e.interpret(request,st.session_state.goal)
                st.session_state.last_error=None
            except Exception as ex:
                st.session_state.last_error=e.safe_error(ex)
                st.session_state.goal=None
        if st.session_state.last_error:st.error('요청 해석 실패 · '+st.session_state.last_error+' (세부정보 비공개)')
g=st.session_state.goal
if g:
    st.markdown('<div class="eyebrow">02 / AI가 이해한 조건</div>',unsafe_allow_html=True)
    st.subheader('이런 하루를 원하시나요?')
    a,b,c,d=st.columns(4)
    a.metric('도시',g['city'] or '확인 필요');b.metric('인원',str(g['people'])+'명' if g['people'] else '미정');c.metric('입력 예산',f"{g['budget']:,}원" if g['budget'] is not None else '미정');d.metric('방문 장소 수',str(g['count'])+'곳' if g['count'] else '유연하게')
    st.write('**방문 날짜 및 시간**',g['date'] or '미정',g['start'] or '미정','~',g['end'] or '미정')
    st.write('**예산 범위**',{'total':'일행 전체','per_person':'1인당','unknown':'미정'}[g['scope']], {'admission':'입장료','all':'전체 여행비','unknown':'범위 미정'}[g['budget_kind']])
    st.write('**관심사**',' · '.join(g['keywords']) or '별도 지정 없음');st.write('**제외 조건**',' · '.join(g['exclude']) or '없음')
    if g['district']:st.write('**권역**',g['district'])
    if g['preferences']:st.write('**추가 요청**',' / '.join(g['preferences']))
    st.caption('해석이 다르면 위 입력칸에 자연어로 정정해 주세요. 추가 요청의 의미는 보존하지만 현재 데이터로 검증할 수 없는 조건도 있습니다.')
    st.caption('관광공사에 전송할 검색어: '+(' · '.join(e.public_search_terms(g)) or '선택 도시의 관광지·문화시설 검색')+' — 공개 장소명·여행 주제만 남겨 주세요.')
    if g['needs']:
        st.info('추가 확인이 필요해요. 위 입력칸에 답해 주세요.\n\n'+'\n\n'.join(g['needs']))
    else:
        st.warning('일정은 성인 기본 관람료 중심의 후보 일정입니다. 식사·교통·특별전 요금, 실시간 운영, 접근성 등은 보장하지 않습니다. 미지정 시간은 10:00~18:00, 체류 60분과 이동 여유 30분을 가정합니다.')
        if st.button('검색어 확인 및 실제 장소 탐색하기 →',type='primary',use_container_width=True):
            with st.spinner('공공데이터와 관광 API를 탐색하고 있어요…'):
                st.session_state.result=e.run(g)
    if st.button('새로운 여행 시작',key='reset'):
        st.session_state.goal=None;st.session_state.result=None
        st.rerun()
r=st.session_state.result
if r and g:
    st.markdown('<div class="eyebrow">03 / 여행 설계 결과</div>',unsafe_allow_html=True)
    st.subheader(f"{g['city']}에서 보내는 하루")
    st.caption(r['mode']+' · 검색 후보는 실제 공공자료 기반이며 예약·결제하지 않습니다.')
    if not r['complete']:st.warning('일부 도구 실행 또는 데이터 조회가 완료되지 않았습니다. 아래 실행 기록을 확인하세요.')
    plan=r['plan']
    if plan:
        a,b,c=st.columns(3);a.metric('확인된 관람료 합계',f"{r['cost']:,}원");b.metric('일정 후보',f'{len(plan)}곳');c.metric('일행',f"{g['people'] or 1}명")
        if g['budget'] is not None:
            cap=g['budget']*(g['people'] or 1) if g['scope']=='per_person' else g['budget']
            st.caption(f'입력한 예산 {cap:,}원 대비 관람료 합계만 계산. 전체 여행비 충족 여부는 확인 불가.')
        if g['count'] and len(plan)<g['count']:st.warning('요청한 장소 수를 모두 채우지 못했습니다. 부분 일정입니다.')
        st.markdown('#### 관람료 기반 후보 일정')
        for x in plan:
            with st.container(border=True):
                st.caption(f"{x['start']}–{x['end']} · {x['district']}")
                st.markdown('**'+x['name']+'**');st.write(x['address']);st.write(f"일행 관람료 {x['cost']:,}원 · 기준일 {x['date']}")
                st.caption(f"출처: {x['source']} · 원본 CSV 행 {x['source_row']}")
        st.bar_chart(pd.DataFrame([{'장소':x['name'],'관람료(원)':x['cost']} for x in plan]).set_index('장소'))
        st.caption('요일별 공공자료의 운영시간 범위에 맞춘 후보입니다. 공휴일·임시 휴관·실제 이동은 방문 전 별도 확인하세요.')
    elif g['intent']=='plan':st.warning('현재 자료만으로 관람료 및 운영시간을 확인할 수 있는 일정 후보를 만들지 못했습니다. 아래 실제 장소 탐색 결과를 참고하세요.')
    st.markdown('#### 실제 장소 탐색')
    if not r['candidates']:st.info('검색된 후보가 없습니다. 다른 표현이나 조건으로 다시 요청해 주세요.')
    for x in r['candidates'][:15]:
        with st.container(border=True):
            st.markdown('**'+x['name']+'**');st.write(x['category'],'·',x['address'])
            fee=x.get('fee_num');st.caption(('성인 기본 관람료 '+f'{int(fee):,}원' if not pd.isna(fee) else '가격 확인 필요')+' · 자료 기준 '+str(x.get('date') or '미상'))
            st.caption(str(x['source'])+' · 위치 '+str(x['source_row']))
    with st.expander('공공자료 검색 근거 및 출처'):
        st.caption('CSV 행 단위 검색 결과. 실제 원본 자료의 기록값을 표시합니다. 독립적인 시설 안내 문서 RAG는 추가 확보 필요.')
        for x in r['evidence']:
            st.write(x['name'],x['source'],f"행 {x['source_row']} · 기준일 {x['date']}")
            st.caption(f"휴관일: {x['closed'] or '미상'} | 평일: {x['weekday_open'] or '미상'}~{x['weekday_close'] or '미상'} | 요금 비고: {x['fee_note'] or '없음'}")
    with st.expander('AI 에이전트 실행 기록'):
        labels={'local_catalog':'지자체 자료 검색','tour_search':'관광공사 API 조회','retrieve_evidence':'근거 행 검색','compare_candidates':'Pandas·NumPy 후보 비교','build_plan':'조건별 일정 계산'}
        for source,tool,obs in r['log']:st.write(f'{source} · {labels.get(tool,tool)} · {obs}')
    st.info('위 입력칸에 “예산을 줄여 줘”, “미술관 대신 박물관을 찾아 줘”처럼 요청하면 이전 조건을 기반으로 다시 해석합니다.')
with st.expander('연결 상태 및 자료 출처'):
    st.write('Gemini 설정:', '등록됨' if os.getenv('GEMINI_API_KEY') and os.getenv('GEMINI_MODEL') else '미등록')
    st.write('TourAPI 설정:', '등록됨' if os.getenv('TOUR_API_KEY') else '미등록')
    st.caption('등록됨은 환경 변수 존재 확인이며 API 인증 성공을 뜻하지 않습니다.')
    if st.button('TourAPI 실제 연결 확인',key='ping'):
        try:
            items=e.api_items('areaBasedList2',{'areaCode':1,'contentTypeId':12,'numOfRows':1});st.success(f'API 응답 수신 · {len(items)}건')
        except Exception as ex:st.error('TourAPI 조회 실패 · '+e.safe_error(ex)+' (상세 비공개)')
    st.markdown('[한국관광공사 국문 관광정보 서비스](https://www.data.go.kr/data/15101578/openapi.do) · [박물관미술관 표준데이터](https://www.data.go.kr/data/15017323/standard.do) · [관광지 표준데이터](https://www.data.go.kr/data/15021141/standard.do)')
    st.caption('V7 시작본 · 실제 장소 정보 기반 · 사용자 입력을 별도 데이터베이스에 저장하지 않습니다. 제공사 및 호스팅 로그 정책은 별도로 적용됩니다.')
