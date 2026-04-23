import streamlit as st
import time
import math
from streamlit_autorefresh import st_autorefresh

# -------------------------
# 設定
# -------------------------
st.set_page_config(layout="wide")
st_autorefresh(interval=60000)

# -------------------------
# CSS
# -------------------------
st.markdown("""
<style>
body { background-color: #f7f7fb; }
.card {
    background: white;
    padding: 20px;
    border-radius: 20px;
    box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    margin-bottom: 20px;
}
.center { text-align: center; }
.big-font { font-size: 26px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# -------------------------
# 初期化
# -------------------------
if "drinks" not in st.session_state:
    st.session_state.drinks = []

if "score" not in st.session_state:
    st.session_state.score = 0

if "beta" not in st.session_state:
    st.session_state.beta = 0.015

# -------------------------
# サイドバー（設定）
# -------------------------
with st.sidebar:
    st.markdown("## ⚙️ 設定")

    # ユーザー情報
    st.markdown("### 👤 ユーザー情報")
    name = st.text_input("名前")
    gender = st.selectbox("性別", ["male", "female"])

    if gender == "male":
        default_height, default_weight = 170, 60
    else:
        default_height, default_weight = 160, 50

    height = st.number_input("身長(cm)", 100, 220, default_height)
    weight = st.number_input("体重(kg)", 30, 150, default_weight)
    age = st.number_input("年齢", 18, 100)

    st.markdown("---")

    # 個人学習
    st.markdown("### 🧠 個人学習")
    user_feel = st.slider("体感の酔い度", 0, 100, int(st.session_state.score))

    if st.button("この酔い具合で学習"):
        predicted = st.session_state.score
        error = user_feel - predicted

        lr = 0.0005
        st.session_state.beta -= lr * error
        st.session_state.beta = max(0.005, min(0.03, st.session_state.beta))

        st.success(f"β更新: {st.session_state.beta:.4f}")

    st.markdown("---")

    # リセット
    st.markdown("### 🔄 リセット")

    if st.button("🧠 学習リセット"):
        st.session_state.beta = 0.015

    if st.button("🍻 履歴リセット"):
        st.session_state.drinks = []

    if st.button("🔄 全リセット"):
        st.session_state.clear()
        st.rerun()

# -------------------------
# 飲酒入力
# -------------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown("### 🍻 飲酒入力")

col1, col2 = st.columns(2)
with col1:
    volume = st.selectbox("量(ml)", [350, 500])
with col2:
    percent = st.number_input("度数(%)", 0.0, 50.0, 4.0, step=0.5)

if st.button("🍻 飲み始め"):
    st.session_state.drinks.append({
        "start": time.time(),
        "volume": volume,
        "percent": percent
    })
    st.success("記録しました")

st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# 計算関数
# -------------------------
def calc_alcohol(volume, percent):
    return volume * percent / 100 * 0.789

def estimate_peak(age, weight, gender):
    peak = 45
    if weight < 55: peak -= 5
    if weight > 75: peak += 5
    if gender == "female": peak -= 5
    if age > 50: peak += 5
    return max(30, min(70, peak))

def absorption(t, peak):
    if t < 5:
        return 0
    elif t < peak:
        return (t - 5) / (peak - 5)
    else:
        return 1

def calc_bac(drinks, weight, gender, age):
    if len(drinks) == 0:
        return 0

    r = 0.68 if gender == "male" else 0.55
    beta = st.session_state.beta
    peak = estimate_peak(age, weight, gender)

    now = time.time()
    total = 0

    for i, d in enumerate(drinks):
        start = d["start"]
        vol = d["volume"]
        per = d["percent"]

        alcohol = calc_alcohol(vol, per)

        if i < len(drinks)-1:
            end = drinks[i+1]["start"]
        else:
            end = now

        t_min = (end - start) / 60
        absorbed = alcohol * absorption(t_min, peak)

        hours = (now - start) / 3600
        metabolized = beta * weight * r * hours

        total += max(0, absorbed - metabolized)

    return total / (weight * r)

def bac_to_score(bac):
    return 100 * (1 - math.exp(-6 * bac))

# -------------------------
# 計算
# -------------------------
bac = calc_bac(st.session_state.drinks, weight, gender, age)
score = bac_to_score(bac)
st.session_state.score = score

# -------------------------
# 表示（酔い度＋画像）
# -------------------------
st.markdown('<div class="card center">', unsafe_allow_html=True)

st.markdown(f'<div class="big-font">🍺 酔い度: {int(score)}</div>', unsafe_allow_html=True)
st.progress(int(score))

def get_image(score):
    if score < 20:
        return "images/normal.gif"
    elif score < 40:
        return "images/tipsy.gif"
    elif score < 60:
        return "images/drunk.gif"
    elif score < 80:
        return "images/very_drunk.gif"
    else:
        return "images/dead_drunk.gif"

st.image(get_image(score), width=250)

st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# BAC表示
# -------------------------
st.markdown('<div class="card center">', unsafe_allow_html=True)
st.markdown(f"### 🧪 BAC: {bac:.3f}%")
st.write(f"β: {st.session_state.beta:.4f}")
st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# 履歴
# -------------------------
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown("### ⏱ 飲酒履歴")

now = time.time()
for d in st.session_state.drinks:
    m = int((now - d["start"]) / 60)
    st.write(f"{m} 分前に開始")

st.markdown(f"### 🍺 合計杯数: {len(st.session_state.drinks)} 杯")
st.markdown('</div>', unsafe_allow_html=True)