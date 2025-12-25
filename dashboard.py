import streamlit as st
import akshare as ak
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# The Setup
st.set_page_config(page_title="Pro Max 金融终端", layout="wide", page_icon="💸")

# join the CSS
st.markdown("""
    <style>
    /* 1. 全局背景色：深邃的黑蓝色，更有金融质感 */
    .stApp {
        background-color: #0e1117;
    }
    
    /* 2. 调整侧边栏背景 */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* 3. 核心：把原本干巴巴的指标卡片，变成“磨砂玻璃”效果的卡片 */
    div[data-testid="metric-container"] {
        background-color: #21262d;
        border: 1px solid #30363d;
        padding: 20px;
        border-radius: 10px; /* 圆角 */
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3); /* 阴影 */
        transition: transform 0.2s; /* 鼠标悬停时的动效准备 */
    }
    
    /* 4. 鼠标悬停在卡片上时，稍微浮起一点（交互感） */
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        border-color: #58a6ff;
    }
    
    /* 5. 修改文字颜色 */
    p {
        color: #c9d1d9;
    }
    h1, h2, h3 {
        color: #ffffff !important;
        font-family: 'Helvetica Neue', sans-serif; /* 更高级的字体 */
    }
    
    /* 6. 专门给“看涨”信号的文字加特效 */
    .bullish-signal {
        color: #00ff41; /* 极客绿 */
        font-weight: bold;
        padding: 5px 10px;
        border: 1px solid #00ff41;
        border-radius: 5px;
        background-color: rgba(0, 255, 65, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

# The input and logic

# input
st.sidebar.header("市场雷达")
days = st.sidebar.slider("📅 时间跨度 (Days)", 30, 365, 120)
ma_short = st.sidebar.number_input("短线均线 (MA)", value=100)
# text_input 是文本输入框，value="AAPL" 是默认显示苹果公司

# symbol is born at here
symbol = st.sidebar.text_input("输入美股代码 (如 AAPL)", value="AAPL")

st.title(f"{symbol.upper()} · Tate的量化终端")
st.markdown("Designed by Tate Tong")
st.write("---")

# the main UI

# 获取数据
@st.cache_data
def get_data(symbol):
    # 1. 把输入转成大写，并去掉多余空格 (防止你输入 "tsla " 报错)
    clean_symbol = symbol.upper().strip()
    # 2. adjust="" 表示不复权，这是获取美股最不容易报错的模式
    return ak.stock_us_daily(symbol=clean_symbol, adjust="")

# --- 修改 3：调用函数时把变量传进去 ---
with st.spinner(f'正在搜索 {symbol} 的数据...'):
    # 把用户输入的 symbol 传给函数
    df = get_data(symbol)

# with st.spinner('正在连接...'):
    # df = get_data().tail(days).copy()

# 注意：为了防止报错，加一行安全检查
if df is None or df.empty:
    st.error(f"❌ 找不到代码为 {symbol} 的股票，请检查拼写！")
    st.stop() # 停止运行后面的代码，防止崩坏

# 截取数据
df = df.tail(days).copy()

# 计算指标
df[f'MA{ma_short}'] = df['close'].rolling(window=ma_short).mean()
current_price = df['close'].iloc[-1]
ma_val = df[f'MA{ma_short}'].iloc[-1]

# --- 💡 展示区：这里看起来会不一样了 ---
col1, col2, col3 = st.columns(3)

# 指标卡片 1
col1.metric(f"{symbol.upper()} 最新收盘价", f"${current_price:,.2f}", f"{(current_price - df['close'].iloc[-2]):.2f}")

# 解释：f 表示 format（格式化），{symbol} 表示把变量的值填在这里
# .upper() 是为了保证即便用户输入小写 tsla，标题显示的也是大写 TSLA
col1.metric(f"{symbol.upper()} 最新收盘价", f"${current_price:,.2f}", f"{(current_price - df['close'].iloc[-2]):.2f}")

# 指标卡片 2
col2.metric(f"MA{ma_short} 均线", f"${ma_val:,.2f}")

# 指标卡片 3 (自定义 HTML 注入)
with col3:
    st.markdown('<div style="font-size: 14px; color: #8b949e; margin-bottom: 5px;">AI 交易信号</div>', unsafe_allow_html=True)
    if current_price > ma_val:
        st.markdown('<div class="bullish-signal">🚀 强势多头 (BUY)</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div style="color: #ff7b72; font-weight: bold; padding: 5px 10px; border: 1px solid #ff7b72; border-radius: 5px; background-color: rgba(255, 123, 114, 0.1);">🔻 空头警报 (SELL)</div>', unsafe_allow_html=True)

st.write("") # 空一行

# --- 图表区 ---
fig = go.Figure()

# K线 (自定义颜色：涨用赛博绿，跌用霓虹红)
fig.add_trace(go.Candlestick(
    x=df['date'], open=df['open'], high=df['high'], low=df['low'], close=df['close'],
    name='Price',
    increasing_line_color="#ffffff", # 涨 - 绿色
    decreasing_line_color='#ff0055'  # 跌 - 红色
))

# 均线
fig.add_trace(go.Scatter(
    x=df['date'], y=df[f'MA{ma_short}'], 
    mode='lines', name=f'MA {ma_short}',
    line=dict(color='#00d9ff', width=2) # 亮蓝色
))

# 图表深度美化
fig.update_layout(
    title="", # 留空，保持简洁
    height=600,
    plot_bgcolor='#0e1117',  # 图表背景与网页融为一体
    paper_bgcolor='#0e1117',
    font=dict(color='#8b949e'), # 坐标轴字体颜色
    xaxis=dict(showgrid=True, gridcolor='#30363d'), # 网格线变暗
    yaxis=dict(showgrid=True, gridcolor='#30363d'),
    margin=dict(l=20, r=20, t=20, b=20) # 去掉白边
)

st.plotly_chart(fig, use_container_width=True)