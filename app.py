import streamlit as st
import pandas as pd
import json

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="PhysEdu AI - 예비 물리 교사를 위한 교육용 툴킷",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling CSS for Premium Aesthetics
st.markdown("""
<style>
    /* Google Fonts Import */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+KR:wght@300;400;700&display=swap');
    
    /* Main Layout Styling */
    html, body, [class*="css"] {
        font-family: 'Outfit', 'Noto Sans KR', sans-serif;
    }
    
    /* Custom Header Design */
    .header-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2.5rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(30, 60, 152, 0.15);
        position: relative;
        overflow: hidden;
    }
    .header-container::after {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 50%;
    }
    .header-title {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-subtitle {
        font-size: 1.1rem;
        font-weight: 300;
        opacity: 0.9;
        margin-top: 0.5rem;
    }
    
    /* Card Component styling */
    .custom-card {
        background-color: #ffffff;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        border: 1px solid #f0f2f6;
        margin-bottom: 1.5rem;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .custom-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
    }
    .dark-card {
        background-color: #111b27;
        color: #ffffff;
        border: 1px solid #233549;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #f0f2f6;
        padding: 6px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease;
        border: none;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        color: #2a5298 !important;
    }
    
    /* Sidebar Styling */
    .sidebar-section {
        background-color: #f7f9fc;
        padding: 1.2rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        border-left: 4px solid #2a5298;
    }
    
    /* Accent text */
    .accent-text {
        color: #2a5298;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to call Gemini API using try-except for error handling
def query_gemini(api_key, prompt, model_name="gemini-2.5-flash"):
    """
    Queries Gemini API using the official SDK. Supports both new google-genai and legacy google-generativeai.
    """
    try:
        # 1. Try using the new google-genai library
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            return response.text
        except (ImportError, AttributeError):
            # 2. Fallback to the legacy google-generativeai library
            import google.generativeai as legacy_genai
            legacy_genai.configure(api_key=api_key)
            model = legacy_genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
    except Exception as e:
        st.error(f"❌ Gemini API 호출 중 오류가 발생했습니다: {str(e)}")
        st.info("API Key가 유효한지 확인하고 네트워크 연결 상태를 점검해 주세요.")
        return None

# ==========================================
# SIDEBAR SETUP
# ==========================================
st.sidebar.markdown("### ⚛️ PhysEdu AI Settings")
st.sidebar.markdown("물리 교육학도 및 예비 교사를 위한 스마트 수업 지원 도구입니다.")

# API Key input
api_key = st.sidebar.text_input(
    "🔑 Gemini API Key 입력", 
    type="password",
    help="Gemini API Key를 입력하세요. 입력된 키는 외부로 유출되지 않으며 브라우저 세션 내에서만 사용됩니다.",
    placeholder="AIzaSy..."
)

# Model selection (allowing custom inputs if needed, e.g. gemini-3.5-flash-lite)
model_choice = st.sidebar.selectbox(
    "🤖 Gemini 모델 선택",
    ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.5-pro", "gemini-3.5-flash-lite"],
    index=0,
    help="기본으로 제공되는 안정적인 모델을 선택하거나 사용하고자 하는 모델을 지정하세요."
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
**💡 사용 가이드**
1. [Google AI Studio](https://aistudio.google.com/)에서 API Key를 발급받으세요.
2. 사이드바에 입력한 후 메인 기능을 활용해 보세요.
3. 탭별로 특화된 교과 설계 기능 및 실시간 대화창을 제공합니다.
""")

# ==========================================
# MAIN PAGE HEADER
# ==========================================
st.markdown("""
<div class="header-container">
    <h1 class="header-title">⚛️ PhysEdu AI Sandbox</h1>
    <p class="header-subtitle">물리 교육 전공자들을 위한 오개념 지도안 설계, 서술형 문제 & 루브릭 평가 도구, 실시간 수업 시뮬레이션 프롬프트 생성기</p>
</div>
""", unsafe_allow_html=True)

# Guard Rails: If no API key is provided, halt and show warnings
if not api_key:
    st.warning("⚠️ **시작하기 전에 Gemini API Key를 입력해 주세요!**")
    st.info("앱을 사용하려면 사이드바(왼쪽)에서 Gemini API Key를 입력하셔야 합니다. Google AI Studio에서 무료로 발급 가능합니다.")
    st.stop()

# ==========================================
# APP TABS SETUP
# ==========================================
tab1, tab2, tab3 = st.tabs([
    "💡 오개념 지도안 도우미 (PCK Builder)", 
    "📝 서술형 문제 & 루브릭 생성기", 
    "💬 실시간 Q&A / 시뮬레이션 프롬프트"
])

# ------------------------------------------
# TAB 1: PCK Builder
# ------------------------------------------
with tab1:
    st.subheader("💡 물리 오개념 지도안 도우미 (PCK Builder)")
    st.write("학생들이 흔히 가지고 있는 물리적 오개념(Alternative Conception)을 파악하고, 이를 바로잡는 탐구 실험과 발문 지도안을 생성합니다.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("##### 🔍 대상 개념 및 주제 선택")
        predefined_concepts = [
            "뉴턴의 제3법칙 (작용 반작용과 힘의 평형 오개념)",
            "전자기 유도 (렌츠의 법칙과 유도 전류 방향)",
            "자유 낙하 운동 (무거운 물체가 먼저 떨어진다는 생각)",
            "일과 에너지 (힘을 주어 들고 서 있는 상태의 물리적 일)",
            "상대성 이론 (시간 팽창과 길이 수축)",
            "직접 입력..."
        ]
        
        selected_concept = st.selectbox("물리 개념 목록", predefined_concepts, index=0)
        
        if selected_concept == "직접 입력...":
            concept_input = st.text_input("직접 물리 주제를 입력하세요 (예: 보일의 법칙, 빛의 굴절 등)", placeholder="여기에 입력하세요...")
        else:
            concept_input = selected_concept
            
        generate_pck_btn = st.button("🔥 오개념 지도안 생성", type="primary", use_container_width=True)

    with col2:
        if generate_pck_btn:
            if not concept_input:
                st.error("물리 주제를 입력하거나 선택해 주세요!")
            else:
                with st.spinner(f"'{concept_input}'에 대한 오개념 및 효과적인 발문/실험 설계안을 생성 중입니다..."):
                    pck_prompt = f"""
                    역할: 중고등학교 물리 교육 전문가이자 교사 양성 대학의 물리교육과 교수.
                    대상: 예비 물리 교사 (사범대학 물리교육과 학부생)
                    주제: {concept_input}
                    
                    요청사항:
                    위 주제에 대해 학생들이 흔히 가지는 대표적인 물리적 오개념(Misconceptions) 2~3가지를 명확히 짚어내고, 이를 효과적으로 깨뜨리고 과학적 개념(Scientific Concept)으로 변화시킬 수 있는 탐구 실험/시각적 자료 아이디어와 수업 중 활용할 수 있는 '핵심 인지 갈등 유발 발문(Cognitive Conflict Prompting Questions)'을 작성해 주세요.
                    
                    출력 형식은 다음 구조를 명확히 지켜 한글로 가독성 있게 작성해 주세요 (Markdown 사용):
                    1. **개념 개요**: 해당 주제의 핵심 물리학적 정의 요약.
                    2. **오개념 1 / 오개념 2 / 오개념 3 (각각 아래 항목 포함)**:
                       - *학생의 오개념 내용*: (실제 학생들이 흔히 말하는 방식의 서술)
                       - *과학적 사실*: (학문적으로 올바른 설명)
                       - *인지 갈등 유발 발문*: (학생들이 모순을 깨닫게 만드는 날카로운 질문 1~2개)
                       - *추천 탐구 활동 / 간이 실험*: (오개념을 시각적으로 반박할 수 있는 실제 실험이나 시뮬레이션 아이디어)
                    3. **교수학적 팁**: 이 단원을 가르칠 때 교사가 유의해야 할 언어적 표현이나 지도 팁.
                    """
                    
                    result = query_gemini(api_key, pck_prompt, model_choice)
                    if result:
                        st.success("✅ 오개념 지도안이 완성되었습니다!")
                        st.markdown(result)
        else:
            st.info("왼쪽 패널에서 물리 주제를 선택한 후 [오개념 지도안 생성] 버튼을 클릭해 주세요.")

# ------------------------------------------
# TAB 2: 서술형 문제 및 루브릭 생성기
# ------------------------------------------
with tab2:
    st.subheader("📝 탐구형 물리 문제 및 루브릭(Rubric) 생성기")
    st.write("단순 계산 문제를 넘어, 실생활 현상 설명이나 탐구형 설계를 요구하는 서술형 1문항과 구체적인 학생 평가 기준표(루브릭)를 설계합니다.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("##### 🛠️ 문항 출제 설정")
        grade = st.selectbox("대상 학년", ["중학교 1~3학년", "고등학교 물리학 I (10~11학년)", "고등학교 물리학 II (11~12학년)", "대학 일반물리학 수준"])
        
        unit = st.text_input("출제 단원 / 물리 개념", value="역학적 에너지 보존", placeholder="예: 전자기파, 파동의 간섭, 열역학 법칙 등")
        
        difficulty = st.select_slider("난이도", options=["하", "중", "상", "최상"])
        
        eval_objective = st.text_area(
            "평가 목표 (선택 사항)", 
            value="실생활 현상에서 역학적 에너지 손실(마찰, 공기 저항)을 고려하여 에너지가 어떻게 보존 및 전환되는지 과학적 언어로 서술 및 논증할 수 있는가?",
            placeholder="예: 정성적인 정전기 유도 현상을 전자의 이동으로 인과 관계를 설명할 수 있는지 평가함."
        )
        
        generate_rubric_btn = st.button("📝 문제 & 루브릭 생성", type="primary", use_container_width=True)

    with col2:
        if generate_rubric_btn:
            if not unit:
                st.error("출제 단원 또는 핵심 개념을 입력해 주세요!")
            else:
                with st.spinner("탐구형 서술형 문제와 채점 루브릭을 디자인 중입니다..."):
                    rubric_prompt = f"""
                    역할: 물리 교육과정 평가 전문가 및 전국 단위 물리 평가 출제위원.
                    요청사항:
                    다음 가이드라인을 바탕으로 서술형 물리 문제 1문항과, 채점 시 객관성과 타당성을 보장하는 다면적 루브릭(Rubric)을 생성해 주세요.
                    
                    [출제 설정]
                    - 학년: {grade}
                    - 단원/개념: {unit}
                    - 난이도: {difficulty}
                    - 평가 목표: {eval_objective}
                    
                    [출력 양식 요구사항 (Markdown 포맷)]
                    1. **서술형 문제 (1문항)**:
                       - 단순 공식을 대입해 계산하는 구조가 아닌, 현상 설명형, 사고 실험 설계, 혹은 실생활의 문제를 분석하고 물리적 원리를 적용하는 '서술형 탐구 문항'으로 제시할 것.
                       - 문제 상황에 필요한 조건이나 상황을 구체적으로 서술할 것.
                    2. **예시 답안**: 
                       - 만점을 받을 수 있는 모범 답안 작성.
                    3. **채점 기준표 (Rubric)**:
                       - 상(100%), 중(60%), 하(30%)에 대한 정량적/정성적 채점 요소를 명시할 것.
                       - 가급적 표(Markdown Table) 형식으로 '평가 요소(예: 물리 개념 적용의 적절성, 논리적 서술 및 인과 관계, 수학적/과학적 도식 표현)', '수준별 세부 성취 기준', '배점'을 구분하여 작성할 것.
                    4. **채점 시 유의사항 / 오류 분석**: 학생들이 범하기 쉬운 실수나 부분 점수 부여 요령 기술.
                    """
                    
                    result = query_gemini(api_key, rubric_prompt, model_choice)
                    if result:
                        st.success("✅ 문항 및 루브릭이 성공적으로 설계되었습니다!")
                        st.markdown(result)
        else:
            st.info("왼쪽 패널에서 학년, 단원, 난이도 및 평가 목표를 입력하고 [문제 & 루브릭 생성] 버튼을 클릭해 주세요.")

# ------------------------------------------
# TAB 3: Q&A / Simulation Prompt Maker
# ------------------------------------------
with tab3:
    st.subheader("💬 실시간 Q&A 및 시뮬레이션 프롬프트 메이커")
    st.write("물리 수업 설계 고민이나 어려운 물리 개념의 교수법을 질문하세요. 예비 교사로서 유용한 조언과 함께, 수업에 활용할 수 있는 Streamlit 시뮬레이션 웹 코드 아이디어 및 프롬프트를 함께 제공합니다.")
    
    # Initialize Chat History
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant", 
                "content": "안녕하세요! 예비 물리교사님. 물리 교육과정, 수업 설계, 혹은 물리학 개념을 학생들에게 가르치는 방법에 대해 질문해 주세요. 수업에서 바로 사용할 수 있는 인터랙티브 시뮬레이션 코드 아이디어(Python/Streamlit)도 함께 알려드릴 수 있습니다."
            }
        ]

    # Show Chat Messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # Chat Input
    if user_input := st.chat_input("물리 교육학이나 수업 시뮬레이션에 대해 무엇이든 질문하세요..."):
        # Display user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
            
        # Call Gemini and stream response (or display with spinner)
        with st.chat_message("assistant"):
            with st.spinner("답변을 구상하는 중..."):
                # System instructions embedded inside prompt to context-tune the assistant
                system_context = """
                당신은 사범대학 물리교육과 학생(예비 물리 교사)들을 멘토링하는 AI 교수입니다.
                상대의 질문에 친절하고 깊이 있는 물리 교육학적 조언(개념 설명, 수업 모형 적용 등)을 제공하세요.
                
                중요 규칙:
                질문자의 질문이 물리 개념 지도나 설명과 관련이 있다면, 답변 마지막 부분에 항상 해당 물리 개념을 학생들이 브라우저에서 인터랙티브하게 마우스로 조작해 볼 수 있는 'Streamlit 기반의 Python 시뮬레이션 코드 아이디어와 이를 작성하기 위해 LLM에 바로 입력할 수 있는 프롬프트(Prompt)'를 구조화된 형태로 함께 제안해 주세요.
                """
                
                # Combine history for context
                full_conversation = system_context + "\n\n"
                for msg in st.session_state.messages[-6:]: # Include last 6 messages to keep context without running out of tokens
                    role_tag = "질문자: " if msg["role"] == "user" else "답변자: "
                    full_conversation += f"{role_tag}{msg['content']}\n"
                
                full_conversation += "답변자: "
                
                response_text = query_gemini(api_key, full_conversation, model_choice)
                
                if response_text:
                    st.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})

    # Optional UI reset for chat
    if len(st.session_state.messages) > 1:
        if st.button("🧹 대화 내역 초기화"):
            st.session_state.messages = [
                {
                    "role": "assistant", 
                    "content": "대화가 초기화되었습니다. 다시 무엇이든 질문해 주세요!"
                }
            ]
            st.rerun()
