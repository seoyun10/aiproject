
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types
import html
import json
import re

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="소감문 작성 도우미",
    page_icon="📝",
    layout="centered"
)

# 미니멀 화이트 디자인
st.markdown("""
<style>
    .stApp {
        background-color: #FFFFFF;
        color: #222222;
    }

    .block-container {
        max-width: 850px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: #222222;
        font-weight: 700;
    }

    .main-title {
        font-size: 35px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 8px;
    }

    .sub-title {
        color: #888888;
        text-align: center;
        margin-bottom: 35px;
    }

    .section-box {
        background-color: #F8F9FA;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 15px;
    }

    .word-count {
        background: #F1F3F5;
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        font-weight: bold;
    }

    div.stButton > button {
        border-radius: 10px;
        height: 45px;
        font-weight: 600;
        border: 1px solid #DDDDDD;
    }

    div.stButton > button[kind="primary"] {
        background-color: #222222;
        color: white;
        border: none;
    }

    .result-box {
        background-color: #F8F9FA;
        border: 1px solid #E9ECEF;
        border-radius: 12px;
        padding: 20px;
    }

    [data-testid="stMetricValue"] {
        font-size: 25px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. 단어 데이터
# ==========================================

word_categories = {
    "배움과 깨달음": {
        "통찰": "사물이나 현상을 꿰뚫어 보는 깊은 이해",
        "일깨우다": "잠자고 있던 생각이나 감각을 깨우다",
        "체득하다": "몸소 체험하여 자기 것으로 만들다",
        "재조명": "기존의 시각에서 벗어나 새로운 관점으로 바라봄",
        "시야": "생각이나 사물을 바라보는 범위",
        "관점": "사물이나 현상을 관찰할 때 그 사람이 보고 생각하는 태도",
        "성찰": "자기의 마음을 반성하고 살핌",
        "반추하다": "어떤 일을 되풀이하여 깊이 생각하다",
        "내면화": "외부의 가치나 지식을 자신의 일부로 받아들임",
        "전환점": "어떤 흐름이나 방향이 바뀌는 계기"
    },

    "감정과 감동": {
        "울림": "마음속 깊이 전해지는 감동이나 여운",
        "여운": "일이 끝난 뒤에도 마음속에 길게 남아 있는 느낌",
        "경외감": "공경하면서 두려워하는 마음",
        "벅차오르다": "감격이나 기쁨 따위가 가슴에 가득 차다",
        "뭉클하다": "갑작스러운 감동으로 가슴이 꽉 차는 듯하다",
        "전율": "무섭거나 감동하여 몸이 떨림",
        "매료되다": "마음이 단단히 홀리어 끌리다",
        "경탄하다": "감탄하며 놀라다",
        "공감대": "서로 같은 생각이나 감정을 느끼는 부분",
        "위안": "괴로움을 덜어 주거나 슬픔을 달래 줌"
    },

    "다짐과 성장": {
        "자양분": "성장이나 발전에 도움이 되는 요소",
        "원동력": "어떤 일을 해 나갈 수 있게 하는 근본적인 힘",
        "발돋움": "더 나은 단계로 나아가기 위한 시작",
        "지평을 넓히다": "경험이나 지식의 범위를 한층 더 확장하다",
        "한층": "이전보다 정도가 더 깊어지거나 높아짐",
        "도약": "한 단계 더 높이 뛰어오름",
        "밑거름": "무엇을 이루는 데 바탕이 되는 기초",
        "마중물": "어떤 결과를 이끌어 내기 위해 먼저 기울이는 노력",
        "정진하다": "마음과 힘을 다하여 앞으로 나아가다",
        "기약하다": "앞으로 다가올 일을 미리 약속하거나 다짐하다"
    }
}


# ==========================================
# 3. Gemini 소감문 생성 함수
# ==========================================

def generate_reflection(
    topic,
    target_length,
    selected_words,
    personal_feeling
):
    api_key = st.secrets["gemini_api"]

    client = genai.Client(api_key=api_key)

    word_text = ", ".join(selected_words)

    prompt = f"""
너는 교육 활동 소감문을 전문적으로 작성하는 작가이다.

다음 조건에 맞춰 소감문을 작성해라.

[교육 주제]
{topic}

[목표 글자 수]
정확히 {target_length}자

[글자 수 계산 기준]
공백과 문장부호를 포함한다.
줄바꿈은 글자 수에서 제외한다.

[반드시 포함할 핵심 단어]
{word_text}

[사용자가 작성한 간단한 소감]
{personal_feeling if personal_feeling.strip() else "별도의 소감 없음"}

[작성 조건]

1. 선택된 핵심 단어를 하나도 빠짐없이 모두 사용한다.
2. 단어의 의미에 맞게 문장 속에 자연스럽게 활용한다.
3. 단어를 억지로 나열하지 않는다.
4. 교육의 내용과 느낀 점을 구체적으로 연결한다.
5. 교육을 통해 깨달은 점과 앞으로의 다짐을 포함한다.
6. 학생이 직접 작성한 것처럼 자연스럽고 진정성 있게 작성한다.
7. 지나치게 어려운 표현이나 과장된 표현은 피한다.
8. 서론, 본론, 결론이 자연스럽게 이어지도록 작성한다.
9. 제목은 작성하지 않는다.
10. 목표 글자 수를 최대한 정확하게 맞춘다.

소감문 본문만 출력해라.
글자 수 안내나 부가 설명은 출력하지 마라.
"""

    best_text = ""

    for attempt in range(4):

        if attempt == 0:
            current_prompt = prompt

        else:
            current_count = len(best_text.replace("\n", ""))

            missing_words = [
                word for word in selected_words
                if word not in best_text
            ]

            current_prompt = f"""
다음 소감문을 수정해라.

[기존 소감문]
{best_text}

[목표 글자 수]
정확히 {target_length}자 (공백 포함, 줄바꿈 제외)

[현재 글자 수]
{current_count}자

[반드시 포함해야 할 단어]
{word_text}

[누락된 단어]
{", ".join(missing_words) if missing_words else "없음"}

[수정 조건]
- 기존 글의 핵심 내용을 최대한 유지한다.
- 선택한 단어를 모두 자연스럽게 포함한다.
- 목표 글자 수에 정확히 맞춘다.
- 공백과 문장부호도 글자 수에 포함한다.
- 제목이나 글자 수 설명 없이 본문만 출력한다.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=current_prompt,
            config=types.GenerateContentConfig(
                temperature=0.7
            )
        )

        result = response.text.strip()

        # 불필요한 마크다운 제거
        result = re.sub(r"^```[a-zA-Z]*\s*", "", result)
        result = re.sub(r"\s*```$", "", result)
        result = result.strip()

        current_count = len(result.replace("\n", ""))

        # 목표 글자 수에 가까운 결과 저장
        if not best_text:
            best_text = result
        elif abs(current_count - target_length) < abs(
            len(best_text.replace("\n", "")) - target_length
        ):
            best_text = result

        # 단어와 글자 수 확인
        missing = [
            word for word in selected_words
            if word not in result
        ]

        if current_count == target_length and not missing:
            return result, True

    return best_text, False


# ==========================================
# 4. 제목
# ==========================================

st.markdown(
    '<div class="main-title">소감문 작성 도우미</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '교육에서 느낀 점을 바탕으로 나만의 소감문을 완성해 보세요.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# 5. 교육 정보 입력
# ==========================================

st.subheader("01. 교육 정보 입력")

topic = st.text_input(
    "어떤 교육에 대한 소감문인가요?",
    placeholder="예: 장애인 인권 교육, 다문화 교육, 안전 교육"
)

target_length = st.number_input(
    "원하는 소감문 글자 수 (공백 포함)",
    min_value=100,
    max_value=5000,
    value=400,
    step=50
)

st.divider()


# ==========================================
# 6. 핵심 단어 선택
# ==========================================

st.subheader("02. 소감문 핵심 단어 선택")

st.caption(
    "총 30개의 단어 중 최소 5개, 최대 20개를 선택하세요."
)

selected_words = []

tabs = st.tabs(list(word_categories.keys()))

for tab, (category, words) in zip(
    tabs, word_categories.items()
):
    with tab:
        st.markdown(f"### {category}")

        for word, meaning in words.items():

            checked = st.checkbox(
                f"**{word}** — {meaning}",
                key=f"word_{word}"
            )

            if checked:
                selected_words.append(word)

        st.caption(
            f"이 카테고리에는 {len(words)}개의 단어가 있습니다."
        )


# 실시간 선택 개수 표시
st.markdown("---")

word_count = len(selected_words)

if word_count < 5:
    st.warning(
        f"현재 {word_count}개 선택 / 최소 5개 필요"
    )
elif word_count > 20:
    st.error(
        f"현재 {word_count}개 선택 / 최대 20개까지 가능합니다."
    )
else:
    st.success(
        f"현재 {word_count}개 선택 완료"
    )

st.divider()


# ==========================================
# 7. 선택 사항: 간단한 소감 입력
# ==========================================

st.subheader("03. 나의 간단한 소감")

st.caption(
    "선택 사항입니다. 직접 느낀 점을 적으면 "
    "소감문에 자연스럽게 반영됩니다."
)

personal_feeling = st.text_area(
    "교육을 통해 느낀 점을 간단히 작성해 보세요.",
    placeholder="예: 평소에는 깊게 생각하지 못했던 문제에 대해 새롭게 알게 되었다.",
    height=120
)

st.divider()


# ==========================================
# 8. 소감문 생성
# ==========================================

st.subheader("04. 소감문 생성")

can_generate = (
    bool(topic.strip())
    and 5 <= word_count <= 20
)

if st.button(
    "✨ 소감문 생성하기",
    type="primary",
    use_container_width=True,
    disabled=not can_generate
):

    try:
        with st.spinner(
            "Gemini AI가 소감문을 작성하고 있습니다..."
        ):

            result, exact = generate_reflection(
                topic,
                target_length,
                selected_words,
                personal_feeling
            )

            st.session_state["reflection"] = result
            st.session_state["exact"] = exact

    except KeyError:
        st.error(
            "Gemini API 키를 찾을 수 없습니다. "
            "Streamlit Secrets 설정을 확인해 주세요."
        )

    except Exception as e:
        st.error(f"소감문 생성 중 오류가 발생했습니다: {e}")


# ==========================================
# 9. 결과 화면
# ==========================================

if "reflection" in st.session_state:

    st.divider()

    st.subheader("05. 생성된 소감문")

    reflection = st.session_state["reflection"]

    # 글자 수 계산: 줄바꿈 제외, 공백 포함
    actual_length = len(reflection.replace("\n", ""))

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "현재 글자 수",
            f"{actual_length}자"
        )

    with col2:
        st.metric(
            "목표 글자 수",
            f"{target_length}자"
        )

    if st.session_state.get("exact", False):
        st.success("목표 글자 수와 선택 단어 조건을 충족했습니다.")
    else:
        st.warning(
            "AI가 목표 글자 수를 정확히 맞추지 못했습니다. "
            "아래에서 직접 수정하거나 다시 생성해 주세요."
        )

    # 직접 수정 가능
    edited_reflection = st.text_area(
        "소감문 수정하기",
        value=reflection,
        height=350,
        key="reflection_editor"
    )

    # 수정 내용 저장
    st.session_state["reflection"] = edited_reflection

    # 수정 후 글자 수
    edited_length = len(
        edited_reflection.replace("\n", "")
    )

    st.caption(
        f"현재 수정된 글자 수: {edited_length}자 "
        f"/ 목표: {target_length}자"
    )

    # 복사하기 버튼
    escaped_text = json.dumps(edited_reflection, ensure_ascii=False)

    copy_html = f"""
    <button id="copyButton"
    style="
        width:100%;
        height:45px;
        background:#222222;
        color:white;
        border:none;
        border-radius:10px;
        font-size:15px;
        font-weight:600;
        cursor:pointer;
    ">
    📋 복사하기
    </button>

    <script>
    const text = {escaped_text};

    document.getElementById("copyButton").onclick = async function() {{
        try {{
            await navigator.clipboard.writeText(text);
            this.innerText = "복사 완료!";
        }} catch (err) {{
            const area = document.createElement("textarea");
            area.value = text;
            document.body.appendChild(area);
            area.select();
            document.execCommand("copy");
            area.remove();
            this.innerText = "복사 완료!";
        }}
    }};
    </script>
    """

    components.html(
        copy_html,
        height=55
    )

    # TXT 다운로드
    st.download_button(
        label="📥 TXT 파일 다운로드",
        data=edited_reflection,
        file_name="소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    # 다시 생성하기
    if st.button(
        "🔄 다시 생성하기",
        use_container_width=True
    ):

        try:
            with st.spinner("새로운 소감문을 작성하고 있습니다..."):

                result, exact = generate_reflection(
                    topic,
                    target_length,
                    selected_words,
                    personal_feeling
                )

                st.session_state["reflection"] = result
                st.session_state["exact"] = exact

                st.rerun()

        except Exception as e:
            st.error(f"다시 생성하는 중 오류가 발생했습니다: {e}")


# ==========================================
# 10. 하단 안내
# ==========================================

st.divider()

st.caption(
    "소감문 작성 도우미 | Powered by Gemini AI"
)

st.caption(
    "AI가 작성한 결과는 실제 경험과 일치하는지 확인한 후 사용하세요."
)
