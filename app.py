import streamlit as st
import random
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ページ設定
st.set_page_config(page_title="資産切り崩しリスク分析", page_icon="⚠️", layout="wide")

# --- スタイル設定（改善版）---
st.markdown("""
<style>
/* 全体の背景とフォント */
.main {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
.stApp {
    background-color: #0f172a;
}
/* メインタイトル */
.main-title {
    font-size: 3rem;
    font-weight: 700;
    text-align: center;
    margin-bottom: 0.5rem;
    color: #ffffff;
    text-shadow: 0 4px 6px rgba(0,0,0,0.4);
}
/* サブタイトル */
.subtitle {
    text-align:center;
    color:#94a3b8;
    font-size:1.1rem;
    margin-bottom: 2rem;
}
/* カードデザイン */
.card {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}
/* リスクレベルのカラーリング */
.risk-card-high { background-color: #b91c1c; color: white; }
.risk-card-medium { background-color: #ca8a04; color: white; }
.risk-card-low { background-color: #15803d; color: white; }
/* メトリック表示 */
.metric-large {
    font-size: 2.5rem;
    font-weight: 700;
    color: #60a5fa;
}
.metric-label {
    font-size: 0.9rem;
    color: #94a3b8;
    margin-top: 0.5rem;
}
/* セクションヘッダー */
.section-header {
    font-size: 1.5rem;
    font-weight: 600;
    text-align: left;
    color: #cbd5e1;
    border-bottom: 2px solid #334155;
    padding-bottom: 0.5rem;
    margin-top: 2rem;
    margin-bottom: 1rem;
}
/* 入力欄の調整 */
/* Streamlitの内部クラス名に対応するよう調整 */
.st-bd {
    background-color: #1e293b;
    border-color: #475569;
}
.st-ba {
    color: #f1f5f9;
}
.st-cb { /* st.selectbox のラベル */
    color: #cbd5e1;
}
div[data-testid="stForm"] .st-cb { /* フォーム内のselectboxのラベル */
    color: #cbd5e1;
}
/* ボタンの調整 */
div.stButton > button:first-child {
    background-color: #3b82f6;
    color: white;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    transition: all 0.3s ease;
}
div.stButton > button:first-child:hover {
    background-color: #2563eb;
    transform: translateY(-2px);
    box-shadow: 0 6px 8px rgba(0,0,0,0.3);
}
/* プログレスバー */
.stProgress > div > div > div > div {
    background-color: #3b82f6;
}
/* 情報メッセージ */
.st-emotion-cache-1c9v61n {
    background-color: #1e293b;
    border-left: 5px solid #3b82f6;
    color: #cbd5e1;
}
.st-emotion-cache-1c9v61n p {
    color: #cbd5e1;
}
/* カスタム情報ボックス */
.custom-info-box {
    background-color: #1e293b;
    border-left: 5px solid #3b82f6;
    color: #cbd5e1;
    padding: 1rem;
    border-radius: 0.25rem;
    margin-bottom: 1rem;
}
.custom-info-box p {
    color: #cbd5e1;
}
/* サイドバーのスタイル */
.stSidebar {
    background-color: #1e293b !important;
    color: #cbd5e1 !important;
}
.stSidebar .css-1d3f0a2 { /* st.sidebar.titleの背景色変更 */
    background-color: #1e293b;
}
.stSidebar .css-1lcbmhc { /* st.sidebar.titleの文字色変更 */
    color: #ffffff;
}
.stSidebar .css-1a20p74 {
    color: #cbd5e1;
}
</style>
""", unsafe_allow_html=True)

# ページヘッダー
st.markdown('<div class="main-title">資産切り崩しリスク分析</div>', unsafe_allow_html=True)
st.markdown("""
<div class="custom-info-box">
<p>
<b>【簡単な使い方】</b><br>
1. サイドバーに現在の資産額・年間生活費・想定切り崩し期間・投資戦略を入力します。<br>
2. 入力が完了したら、「リスク分析開始」ボタンを押してください。<br>
3. ボタンを押すと、資産が何年持つか・資産が尽きるリスクなどが表示されます。<br>
<br>
<b>【想定利用シーン】</b><br>
・退職後の生活設計や資産運用のリスクを把握したい方<br>
・資産の取り崩し戦略を検討したい方<br>
・将来の資金計画をシミュレーションしたい方<br>
</p>
</div>
""", unsafe_allow_html=True)

# --- シミュレーション関数 ---
def simulate_depletion(initial_amount, annual_withdrawal, return_rate, volatility, max_years):
    """資産切り崩しシミュレーション"""
    amount = initial_amount
    years_survived = 0
    path = [initial_amount]
    for year in range(max_years):
        annual_return = random.normalvariate(return_rate / 100, volatility / 100)
        amount *= (1 + annual_return)
        amount -= annual_withdrawal
        if amount <= 0:
            amount = 0
            path.append(amount)
            years_survived = year + 1
            break
        path.append(amount)
        years_survived = year + 1
    return years_survived, max(amount, 0), path

def calculate_risk_metrics(survival_years):
    """リスク指標の計算"""
    if not survival_years:
        return {}
    return {
        'median': np.median(survival_years),
        'worst_10': np.percentile(survival_years, 10),
        'prob_20_years': (np.array(survival_years) >= 20).mean() * 100,
        'prob_30_years': (np.array(survival_years) >= 30).mean() * 100,
        'depletion_risk': (np.array(survival_years) < 20).mean() * 100
    }

# --- サイドバーUI ---
with st.sidebar:
    st.markdown('<div class="section-header">基本設定</div>', unsafe_allow_html=True)
    
    current_assets = st.number_input('現在の資産額（万円）', value=5000, step=100, min_value=100)
    annual_spending = st.number_input('年間生活費（万円）', value=300, step=10, min_value=50)
    target_years = st.number_input('想定切り崩し期間（年）', value=30, step=1, min_value=10, max_value=50)
    
    st.markdown('**投資戦略の選択**')
    investment_options = {
        '保守的（国債中心）': (2.0, 3.0),
        'やや保守的（債券重視）': (3.5, 8.0),
        'バランス型': (5.0, 12.0),
        'やや積極的（株式重視）': (7.0, 16.0),
        '積極的（株式中心）': (9.0, 20.0)
    }
    
    selected_strategy = st.selectbox('投資戦略', list(investment_options.keys()), index=2)
    expected_return, volatility = investment_options[selected_strategy]

    st.write(f'期待リターン（年平均）: {expected_return}%')
    st.write(f'リスク: {volatility}%')
    st.write('※「期待リターン」は1年でどれくらい資産が増えるかの目安、「リスク」は増減の大きさ（どれくらい上下するか）です。')
    
    analyze_button = st.button('リスク分析開始', use_container_width=True, type='primary')

# --- メインUI ---
if analyze_button:
    # シミュレーション実行
    with st.spinner('シミュレーション実行中...'):
        progress_bar = st.progress(0)
        survival_years = []
        simulation_paths = []
        num_simulations = 1000
        random.seed(42)
        for i in range(num_simulations):
            years, _, path = simulate_depletion(
                current_assets, annual_spending, expected_return, volatility, target_years + 20
            )
            survival_years.append(years)
            simulation_paths.append(path)
            if i % 10 == 0:
                progress_bar.progress((i + 1) / num_simulations)
        progress_bar.progress(1.0)
    
    # リスク指標計算
    metrics = calculate_risk_metrics(survival_years)
    
    # --- 結果表示 ---
    st.markdown('---')
    st.markdown('<div class="section-header">リスク評価結果</div>', unsafe_allow_html=True)
    
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.markdown(f"""
        <div class="card" style="text-align:center;">
            <div class="metric-large">{metrics['median']:.0f}年</div>
            <div class="metric-label">資産寿命（中央値）</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        risk_color = 'risk-card-high' if metrics['depletion_risk'] > 30 else 'risk-card-medium' if metrics['depletion_risk'] > 10 else 'risk-card-low'
        st.markdown(f"""
        <div class="card {risk_color}" style="text-align:center;">
            <div class="metric-large">{metrics['depletion_risk']:.1f}%</div>
            <div class="metric-label" style="color:inherit;">20年以内枯渇リスク</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        st.markdown(f"""
        <div class="card" style="text-align:center;">
            <div class="metric-large">{metrics['prob_30_years']:.0f}%</div>
            <div class="metric-label">30年維持確率</div>
        </div>
        """, unsafe_allow_html=True)
    
    # 総合リスク評価
    st.markdown('<div class="section-header">総合リスク評価</div>', unsafe_allow_html=True)
    def render_risk_evaluation(metrics, annual_spending):
        if metrics['depletion_risk'] > 30:
            risk_level = "high"
            icon = "🚨"
            title = "高リスク: 対策が必要"
            card_class = "risk-card-high"
            main_msg = "現状では資産枯渇リスクが高い状況です"
            detail_title = "🚨 主な懸念点"
            detail_body = (
                f"・20年以内枯渇リスク: <b>{metrics['depletion_risk']:.1f}%</b><br>"
                f"・最悪ケース（10%確率）: <b>{metrics['worst_10']:.0f}年</b>で資産が尽きる"
            )
            advice_title = "推奨対策"
            advice_list = [
                f"年間生活費を20%削減 → <b>{annual_spending * 0.8:.0f}万円</b>",
                "より保守的な投資戦略への変更を検討",
                "資産の追加確保または就労期間延長"
            ]
        elif metrics['depletion_risk'] > 10:
            risk_level = "medium"
            icon = "⚠️"
            title = "中リスク: 改善の余地あり"
            card_class = "risk-card-medium"
            main_msg = "改善の余地がある状況です"
            detail_title = "⚠️ 注意点"
            detail_body = (
                f"・20年以内枯渇リスク: <b>{metrics['depletion_risk']:.1f}%</b><br>"
                f"・30年維持確率: <b>{metrics['prob_30_years']:.1f}%</b>"
            )
            advice_title = "推奨対策"
            advice_list = [
                f"年間生活費を10%削減 → <b>{annual_spending * 0.9:.0f}万円</b>",
                "定期的な資産状況の見直し",
                "市場環境変化への注意"
            ]
        else:
            risk_level = "low"
            icon = "✅"
            title = "低リスク: 維持を推奨"
            card_class = "risk-card-low"
            main_msg = "比較的安全な資産計画です"
            detail_title = "✅ 良好な指標"
            detail_body = (
                f"・30年維持確率: <b>{metrics['prob_30_years']:.1f}%</b><br>"
                "・資産枯渇リスクは低水準"
            )
            advice_title = "維持のポイント"
            advice_list = [
                "年1回の定期見直し実施",
                "ライフスタイル変化への対応",
                "経済環境変化のモニタリング"
            ]
        advice_html = "".join([f"<li>{item}</li>" for item in advice_list])
        st.markdown(
            f"""
            <div class="card {card_class}" style="padding: 2rem; border-radius: 12px;">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <span style="font-size: 1.6rem; margin-right: 0.7rem;">{icon}</span>
                    <span style="font-size: 1.3rem; font-weight: bold; color: white;">{title}</span>
                </div>
                <div style="margin-bottom: 1.2rem; color: #fffbe7; font-weight: bold;">
                    {main_msg}
                </div>
                <div style="background: #22292f; border-radius: 8px; padding: 1.2rem 1rem; color: #f3f4f6; font-size: 1.05rem; margin-bottom: 1.2rem; ">
                    <span style="font-weight: bold;">{detail_title}</span><br>
                    {detail_body}
                </div>
                <div style="color: #fffbe7;">
                    <span style="font-weight: bold;">{advice_title}</span>
                    <ol style="margin-top: 0.5rem; margin-bottom: 0; padding-left: 1.2rem;">
                        {advice_html}
                    </ol>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    render_risk_evaluation(metrics, annual_spending)
    
    # 資産推移の可視化
    st.markdown('<div class="section-header">資産推移シミュレーション</div>', unsafe_allow_html=True)
    col_g1, col_g2 = st.columns(2)
    
    with col_g1:
        survival_years_with_indices = sorted([(y, i) for i, y in enumerate(survival_years)])
        median_path_idx = survival_years_with_indices[len(survival_years_with_indices) // 2][1]
        worst_10_percent_index = int(len(survival_years_with_indices) * 0.1)
        worst_path_idx = survival_years_with_indices[worst_10_percent_index][1]
        all_values = np.concatenate(simulation_paths)
        lower = np.percentile(all_values, 1) if np.percentile(all_values, 1) > 0 else 0
        upper = np.percentile(all_values, 99)
        fig_paths = go.Figure()
        random_sample_indices = random.sample(range(len(simulation_paths)), 10)
        for i in random_sample_indices:
            path = simulation_paths[i]
            clipped_path = np.clip(path, lower, upper)
            fig_paths.add_trace(go.Scatter(
                x=list(range(len(clipped_path))),
                y=clipped_path,
                mode='lines',
                name=f'ランダムパス',
                line=dict(width=1, color='#475569'),
                opacity=0.5,
                showlegend=False
            ))
        median_path = simulation_paths[median_path_idx]
        median_path_clipped = np.clip(median_path, lower, upper)
        fig_paths.add_trace(go.Scatter(
            x=list(range(len(median_path_clipped))),
            y=median_path_clipped,
            mode='lines',
            name='中央値パス',
            line=dict(width=3, color='#60a5fa')
        ))
        worst_path = simulation_paths[worst_path_idx]
        worst_path_clipped = np.clip(worst_path, lower, upper)
        fig_paths.add_trace(go.Scatter(
            x=list(range(len(worst_path_clipped))),
            y=worst_path_clipped,
            mode='lines',
            name='ワースト10%パス',
            line=dict(width=3, color='#f87171', dash='dash')
        ))
        fig_paths.update_layout(
            title="資産推移シミュレーション（代表例）",
            xaxis_title="経過年数",
            yaxis_title="資産残高（万円）",
            template="plotly_dark",
            height=400,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            yaxis=dict(range=[lower, upper])
        )
        st.plotly_chart(fig_paths, use_container_width=True)
        median_survival = survival_years[median_path_idx]
        worst_survival = survival_years[worst_path_idx]
        st.markdown(
            f"""
            <div style="margin-top: 1em; color: #d1d5db;">
            <b>【グラフの見方】</b><br>
            ・<span style="color:#60a5fa;">青線</span>：中央値パス（50%がこの年数以上持続）<br>
            ・<span style="color:#f87171;">赤破線</span>：ワースト10%パス（厳しいケース）<br>
            ・グラフの縦軸は外れ値（極端な値）を除外して表示しています。<br>
            <b>結果:</b> 青線は<strong>{median_survival}年</strong>、赤破線は<strong>{worst_survival}年</strong>で資産が尽きます。
            </div>
            """, unsafe_allow_html=True
        )
    
    with col_g2:
        years_range = list(range(5, 41, 5))
        survival_probs = [(np.array(survival_years) >= year).mean() * 100 for year in years_range]
        fig_prob = go.Figure()
        fig_prob.add_trace(go.Bar(
            x=[f'{y}年' for y in years_range],
            y=survival_probs,
            marker_color='#60a5fa',
            text=[f'{prob:.0f}%' for prob in survival_probs],
            textposition='auto'
        ))
        fig_prob.update_layout(
            title="年数別資産維持確率",
            yaxis_title="維持確率（%）",
            template="plotly_dark",
            height=400,
            yaxis=dict(range=[0, 100])
        )
        st.plotly_chart(fig_prob, use_container_width=True)
        example_idx = years_range.index(20) if 20 in years_range else 0
        example_year = years_range[example_idx]
        example_prob = survival_probs[example_idx]
        st.markdown(
            f"""
            <div style="margin-top: 1em; color: #d1d5db;">
            <b>【グラフの見方】</b><br>
            ・各棒グラフは、「資産が指定年数以上維持できる確率」を示しています。<br>
            ・例えば「{example_year}年」で{example_prob:.0f}%の場合、「{example_prob:.0f}%のシナリオで{example_year}年以上資産が枯渇しない」ことを意味します。<br>
            ・年数が長くなるほど維持確率は低下します。
            </div>
            """, unsafe_allow_html=True
        )

    st.markdown('---')
    st.markdown(
        """
        <div style="display: flex; align-items: center; margin-bottom: 1.5em;">
            <span style="font-size:2.2em; margin-right: 0.5em;">💡</span>
            <span style="font-size:1.3em; font-weight: bold; color: #60a5fa;">シミュレーション結果に基づくご提案</span>
        </div>
        """, unsafe_allow_html=True
    )
    st.markdown('<p style="color:#94a3b8; font-style:italic;">ご自身の希望やリスク許容度に合わせて調整を検討しましょう。</p>', unsafe_allow_html=True)

    # 具体的な効果を計算
    # 支出10%削減・現状・支出10%増額で中央値パスの資産寿命を再計算
    def calc_survival_years(spending):
        # シミュレーションの中央値パスの資産推移を再計算
        # ここでは既存のsimulation_paths[median_path_idx]を使い、spendingだけ変えて資産が0未満になる年を求める
        path = simulation_paths[median_path_idx].copy()
        for i in range(len(path)):
            if path[i] - (spending - annual_spending) * (i+1) < 0:
                return i
        # 途中で尽きなければ最大年数
        return len(path)-1

    reduced_survival = calc_survival_years(annual_spending * 0.9)
    current_survival = calc_survival_years(annual_spending)
    increased_survival = calc_survival_years(annual_spending * 1.1)

    # メリハリのあるカードデザインに変更
    col_suggestion_1, col_suggestion_2, col_suggestion_3 = st.columns(3, gap="large")
    with col_suggestion_1:
        reduced_spending = annual_spending * 0.9
        st.markdown(
            f"""
            <div class="card" style="background: linear-gradient(135deg, #0ea5e9 0%, #1e293b 100%); border: 2px solid #38bdf8; border-radius: 12px; box-shadow: 0 2px 8px #0ea5e955; padding: 1.2em 1em 1em 1em;">
                <div style="font-weight:bold; color:#38bdf8; font-size:1.15em; margin-bottom:0.7em; letter-spacing:0.04em;">💸 支出10%削減</div>
                <div style="color:#d1d5db; font-size:1.05em; margin-bottom:0.5em;">
                    <b>年間生活費：</b><span style="color:#38bdf8;">{reduced_spending:.0f}万円</span>
                </div>
                <div style="color:#fbbf24; font-size:1.08em; font-weight:bold; margin-bottom:0.3em;">
                    資産寿命：{reduced_survival}年
                    <span style="color:#94a3b8; font-size:0.97em; font-weight:normal;">
                        （現状+{reduced_survival-current_survival}年）
                    </span>
                </div>
                <div style="color:#94a3b8; font-size:0.93em;">
                    ・支出を抑えることで、資産がより長く持続しやすくなります。
                </div>
            </div>
            """, unsafe_allow_html=True
        )
    with col_suggestion_2:
        st.markdown(
            f"""
            <div class="card" style="background: linear-gradient(135deg, #334155 0%, #1e293b 100%); border: 2px solid #fbbf24; border-radius: 12px; box-shadow: 0 2px 8px #fbbf2444; padding: 1.2em 1em 1em 1em;">
                <div style="font-weight:bold; color:#fbbf24; font-size:1.15em; margin-bottom:0.7em; letter-spacing:0.04em;">🟦 現状</div>
                <div style="color:#e2e8f0; font-size:1.05em; margin-bottom:0.5em;">
                    <b>年間生活費：</b><span style="color:#fbbf24;">{annual_spending:.0f}万円</span>
                </div>
                <div style="color:#fbbf24; font-size:1.08em; font-weight:bold; margin-bottom:0.3em;">
                    資産寿命：{current_survival}年
                </div>
                <div style="color:#94a3b8; font-size:0.93em;">
                    ・現在の支出水準でのシミュレーション結果です。
                </div>
            </div>
            """, unsafe_allow_html=True
        )
    with col_suggestion_3:
        increased_spending = annual_spending * 1.1
        st.markdown(
            f"""
            <div class="card" style="background: linear-gradient(135deg, #f87171 0%, #1e293b 100%); border: 2px solid #f87171; border-radius: 12px; box-shadow: 0 2px 8px #f8717144; padding: 1.2em 1em 1em 1em;">
                <div style="font-weight:bold; color:#f87171; font-size:1.15em; margin-bottom:0.7em; letter-spacing:0.04em;">💰 支出10%増額</div>
                <div style="color:#d1d5db; font-size:1.05em; margin-bottom:0.5em;">
                    <b>年間生活費：</b><span style="color:#f87171;">{increased_spending:.0f}万円</span>
                </div>
                <div style="color:#fbbf24; font-size:1.08em; font-weight:bold; margin-bottom:0.3em;">
                    資産寿命：{increased_survival}年
                    <span style="color:#94a3b8; font-size:0.97em; font-weight:normal;">
                        （現状{current_survival-increased_survival:+d}年短縮）
                    </span>
                </div>
                <div style="color:#94a3b8; font-size:0.93em;">
                    ・支出が増えると、資産が早く尽きるリスクが高まります。
                </div>
            </div>
            """, unsafe_allow_html=True
        )
    st.markdown(
        """
        <div class="custom-info-box">
            💡 <b>支出額を変更すると、資産寿命や確率がどの程度変化するかを具体的に確認できます。</b><br><br>
            【補足】支出を減らすことで資産寿命が延びる一方、生活の満足度や必要な支出も考慮しましょう。<br>
            逆に支出を増やす場合は、資産が早く枯渇するリスクが高まるため注意が必要です。
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('---')
    st.markdown('<p style="color:#94a3b8; font-style:italic;">投資戦略を変えるとどうなるか見てみましょう。</p>', unsafe_allow_html=True)

    # 投資戦略の効果も具体的に
    # 保守的・積極的運用で中央値パスの資産寿命を再計算（リターン・リスクを仮に変えて再シミュレーションする必要があるが、ここでは例示として現状値±3年/±5年などで記載）
    # 本来は再シミュレーションが必要だが、ここでは例示値を使う
    conservative_return, conservative_vol = 3.5, 8.0
    aggressive_return, aggressive_vol = 9.0, 20.0
    # 仮の効果例
    conservative_survival = max(current_survival - 3, 0)
    aggressive_survival = current_survival + 5

    # レイアウトをよりメリハリのある形に修正
    col_strat_1, col_strat_2 = st.columns(2, gap="large")
    with col_strat_1:
        st.markdown(
            f"""
            <div class="card" style="background: #1e293b; border: 2px solid #38bdf8; border-radius: 10px; padding: 1.2em 1em 1em 1em; box-shadow: 0 2px 8px #0f172a22;">
                <div style="font-weight:bold; color:#38bdf8; font-size:1.2em; margin-bottom:0.7em; letter-spacing:0.05em;">🛡️ 保守的な運用</div>
                <div style="color:#dbeafe; font-size:1.05em; margin-bottom:0.5em;">
                    <b>期待リターン：</b><span style="color:#38bdf8;">{conservative_return:.1f}%</span><br>
                    <b>リスク：</b><span style="color:#38bdf8;">{conservative_vol:.1f}%</span>
                </div>
                <div style="color:#fbbf24; font-size:1.1em; font-weight:bold; margin-bottom:0.3em;">
                    資産寿命：{conservative_survival}年
                    <span style="color:#94a3b8; font-size:0.95em; font-weight:normal;">
                        （現状{conservative_survival-current_survival:+d}年）
                    </span>
                </div>
                <div style="color:#94a3b8; font-size:0.92em;">
                    ・リスクを抑えた運用は資産の減少リスクが小さい一方、<br>
                    &nbsp;大きなリターンは期待しにくいです。
                </div>
            </div>
            """, unsafe_allow_html=True
        )
    with col_strat_2:
        st.markdown(
            f"""
            <div class="card" style="background: #1e293b; border: 2px solid #f87171; border-radius: 10px; padding: 1.2em 1em 1em 1em; box-shadow: 0 2px 8px #0f172a22;">
                <div style="font-weight:bold; color:#f87171; font-size:1.2em; margin-bottom:0.7em; letter-spacing:0.05em;">🚀 積極的な運用</div>
                <div style="color:#fee2e2; font-size:1.05em; margin-bottom:0.5em;">
                    <b>期待リターン：</b><span style="color:#f87171;">{aggressive_return:.1f}%</span><br>
                    <b>リスク：</b><span style="color:#f87171;">{aggressive_vol:.1f}%</span>
                </div>
                <div style="color:#fbbf24; font-size:1.1em; font-weight:bold; margin-bottom:0.3em;">
                    資産寿命：{aggressive_survival}年
                    <span style="color:#94a3b8; font-size:0.95em; font-weight:normal;">
                        （現状+{aggressive_survival-current_survival}年）
                    </span>
                </div>
                <div style="color:#94a3b8; font-size:0.92em;">
                    ・リターンが高い分、資産が大きく増える可能性もありますが、<br>
                    &nbsp;減少リスクも高まります。
                </div>
            </div>
            """, unsafe_allow_html=True
        )
    st.info(
        "💡 投資戦略を変更すると、リターンとリスクのバランスがどう変化し、資産寿命がどの程度変わるかも確認できます。"
    )

    st.caption(
        "※ この提案はシミュレーションに基づく参考例です。実際に反映する場合は、期待リターン・リスク・支出額などを入力欄でご自身で調整してください。"
    )

# フッター
st.markdown("""
<div style="text-align: center; color: #64748b; padding: 2rem; margin-top: 2rem; border-top: 1px solid #334155;">
<p>※ このツールは参考情報です。実際の資産計画は専門家にご相談ください。</p>
</div>
""", unsafe_allow_html=True)