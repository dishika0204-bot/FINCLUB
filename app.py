import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from leads_handler import append_lead

# Page Config
st.set_page_config(page_title="Market Securities Terminal 2026", layout="wide", initial_sidebar_state="expanded")

# Ticker Mapping Dictionary (2026 Leaders)
GLOBAL_TICKERS = {
    "USA": {
        "Technology": {"Nvidia": "NVDA", "Apple": "AAPL", "Microsoft": "MSFT", "Alphabet": "GOOGL", "Amazon": "AMZN", "Meta": "META", "Tesla": "TSLA", "Broadcom": "AVGO", "Oracle": "ORCL", "AMD": "AMD"},
        "Banking": {"JPMorgan": "JPM", "Bank of America": "BAC", "Wells Fargo": "WFC", "Citigroup": "C", "Goldman Sachs": "GS", "Morgan Stanley": "MS", "US Bancorp": "USB", "PNC": "PNC", "Truist": "TFC", "Capital One": "COF"},
        "Healthcare": {"UnitedHealth": "UNH", "Johnson & Johnson": "JNJ", "Eli Lilly": "LLY", "AbbVie": "ABBV", "Merck": "MRK", "Pfizer": "PFE", "Thermo Fisher": "TMO", "Danaher": "DHR", "Abbott": "ABT", "Bristol Myers": "BMY"},
        "Energy": {"ExxonMobil": "XOM", "Chevron": "CVX", "ConocoPhillips": "COP", "EOG Resources": "EOG", "Schlumberger": "SLB", "Marathon": "MPC", "Phillips 66": "PSX", "Valero": "VLO", "Occidental": "OXY", "Hess": "HES"},
        "Consumer Goods": {"Procter & Gamble": "PG", "Coca-Cola": "KO", "PepsiCo": "PEP", "Walmart": "WMT", "Costco": "COST", "Philip Morris": "PM", "Altria": "MO", "Estee Lauder": "EL", "Colgate": "CL", "Kimberly-Clark": "KMB"}
    },
    "India": {
        "Technology": {"TCS": "TCS.NS", "Infosys": "INFY.NS", "Wipro": "WPRO.NS", "HCL Tech": "HCLTECH.NS", "Tech Mahindra": "TECHM.NS", "LTIMindtree": "LTIM.NS", "Persistent": "PERSISTENT.NS", "Coforge": "COFORGE.NS", "Mphasis": "MPHASIS.NS", "Cyient": "CYIENT.NS"},
        "Banking": {"HDFC Bank": "HDFCBANK.NS", "ICICI Bank": "ICICIBANK.NS", "SBI": "SBIN.NS", "Kotak Mahindra": "KOTAKBANK.NS", "Axis Bank": "AXISBANK.NS", "IndusInd Bank": "INDUSINDBK.NS", "Bank of Baroda": "BANKBARODA.NS", "PNB": "PNB.NS", "IDFC First": "IDFCFIRSTB.NS", "Yes Bank": "YESBANK.NS"},
        "Healthcare": {"Sun Pharma": "SUNPHARMA.NS", "Dr Reddy": "DRREDDY.NS", "Cipla": "CIPLA.NS", "Divis Labs": "DIVISLAB.NS", "Apollo Hospitals": "APOLLOHOSP.NS", "Lupin": "LUPIN.NS", "Aurobindo": "AUROPHARMA.NS", "Biocon": "BIOCON.NS", "Torrent Pharma": "TORNTPHARM.NS", "Zydus Life": "ZYDUSLIFE.NS"},
        "Energy": {"Reliance": "RELIANCE.NS", "ONGC": "ONGC.NS", "NTPC": "NTPC.NS", "Power Grid": "POWERGRID.NS", "Coal India": "COALINDIA.NS", "IOC": "IOC.NS", "BPCL": "BPCL.NS", "GAIL": "GAIL.NS", "Tata Power": "TATAPOWER.NS", "Adani Green": "ADANIGREEN.NS"},
        "Consumer Goods": {"HUL": "HINDUNILVR.NS", "ITC": "ITC.NS", "Nestle India": "NESTLEIND.NS", "Britannia": "BRITANNIA.NS", "Tata Consumer": "TATACONSUM.NS", "Dabur": "DABUR.NS", "Godrej": "GODREJCP.NS", "Marico": "MARICO.NS", "Colgate India": "COLPAL.NS", "P&G Health": "PGHH.NS"}
    },
    "UK": {
        "Technology": {"Sage": "SGE.L", "Dechra": "DPH.L", "Micro Focus": "MRO.L", "Rightmove": "RMV.L", "Auto Trader": "AUTO.L", "Aveva": "AVV.L", "Kainos": "KAIN.L", "Ascential": "ASC.L", "Bytes": "BYIT.L", "Next Fifteen": "NXG.L"},
        "Banking": {"HSBC": "HSBA.L", "Barclays": "BARC.L", "Lloyds": "LLOY.L", "NatWest": "NWG.L", "Standard Chartered": "STAN.L", "OSB Group": "OSB.L", "Close Brothers": "CBG.L", "Bank of Georgia": "BGEO.L", "TBC Bank": "TBCG.L", "Vistry": "VTY.L"},
        "Healthcare": {"AstraZeneca": "AZN.L", "GSK": "GSK.L", "Hikma": "HIK.L", "Smith & Nephew": "SN.L", "ConvaTec": "CTEC.L", "Medica": "MDZ.L", "Indivior": "INDV.L", "Genuit": "GEN.L", "Ergomed": "ERGO.L", "EKF": "EKF.L"},
        "Energy": {"Shell": "SHEL.L", "BP": "BP.L", "National Grid": "NG.L", "SSE": "SSE.L", "Centrica": "CNA.L", "Diversified Energy": "DEC.L", "EnQuest": "ENQ.L", "Tullow Oil": "TLW.L", "Harbour Energy": "HBR.L", "IOG": "IOG.L"},
        "Consumer Goods": {"Unilever": "ULVR.L", "Diageo": "DGE.L", "Reckitt Benckiser": "RKT.L", "BAT": "BATS.L", "Imperial Brands": "IMB.L", "Tesco": "TSCO.L", "Sainsbury's": "SBRY.L", "AG Barr": "BAG.L", "Tate & Lyle": "TATE.L", "Cranswick": "CWK.L"}
    },
    "China": {
        "Technology": {"Tencent": "0700.HK", "Alibaba": "9988.HK", "Meituan": "3690.HK", "Xiaomi": "1810.HK", "JD.com": "9618.HK", "Baidu": "9888.HK", "NetEase": "9999.HK", "SMIC": "0981.HK", "AAC": "2018.HK", "Kingdee": "0268.HK"},
        "Banking": {"ICBC": "1398.HK", "CCB": "0939.HK", "Bank of China": "3988.HK", "Agri Bank": "1288.HK", "Bank of Comm": "3328.HK", "Hang Seng": "0011.HK", "CITIC": "0998.HK", "PSBC": "1658.HK", "SOHO": "0410.HK", "Shengjing": "2066.HK"},
        "Healthcare": {"CSPC": "1093.HK", "Sino Biopharm": "1177.HK", "Wuxi Bio": "2269.HK", "Alibaba Health": "0241.HK", "Hansoh": "3692.HK", "3SBio": "1530.HK", "Sinopharm": "1099.HK", "CMMB": "0867.HK", "Pharmaron": "3759.HK", "CR Pharma": "3320.HK"},
        "Energy": {"PetroChina": "0857.HK", "Sinopec": "0386.HK", "CNOOC": "0883.HK", "Shenhua": "1088.HK", "Poly GCL": "3800.HK", "China Gas": "0384.HK", "CR Power": "0836.HK", "CGN Power": "1816.HK", "Kunlun": "0135.HK", "Datang": "0991.HK"},
        "Consumer Goods": {"China Res Beer": "0291.HK", "Want Want": "0151.HK", "Mengniu": "2319.HK", "Hengan": "1044.HK", "Tingyi": "0322.HK", "Tsingtao": "0168.HK", "CR Power": "0836.HK", "H&H": "1112.HK", "Vinda": "3331.HK", "Chow Tai Fook": "1929.HK"}
    }
}

# Injecting Deep Blue (#0A192F) and Gold (#FFD700) aesthetic overrides
st.markdown("""
    <style>
    .stApp {
        background-color: #0A192F;
    }
    .stMetric {
        background-color: #112240;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #FFD700;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.4);
    }
    div[data-testid="stMetricValue"] {
        color: #E6F1FF;
    }
    div[data-testid="stMetricDelta"] {
        color: #64FFDA;
    }
    h1, h2, h3, h4, p, label, span {
        color: #CCD6F6;
    }
    .st-emotion-cache-1wmy9hl {
        background-color: #0A192F;
    }
    </style>
""", unsafe_allow_html=True)

# Main App Title
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@900&display=swap');
    .finclub-title {
        font-family: 'Montserrat', sans-serif;
        text-align: center;
        font-size: 4.5rem;
        background: linear-gradient(45deg, #00d4ff, #00ff88, #FFD700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
        padding-bottom: 0px;
        letter-spacing: 4px;
        font-weight: 900;
    }
    </style>
    <div class="finclub-title">FINCLUB</div>
""", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #64FFDA; font-size: 1.2rem; letter-spacing: 1px;'>Advanced Securities & Global Terminal</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar
st.sidebar.title("Global Markets Terminal")
st.sidebar.markdown("Navigate regional exchanges securely.")

selected_country = st.sidebar.selectbox("Step 1: Select Country", list(GLOBAL_TICKERS.keys()))
industries = GLOBAL_TICKERS[selected_country]

selected_industry = st.sidebar.selectbox("Step 2: Select Industry", list(industries.keys()))
stocks = industries[selected_industry]

selected_stock_display = st.sidebar.selectbox("Step 3: Select 2026 Market Leader", list(stocks.keys()))
ticker_symbol = stocks[selected_stock_display]

# Fetch Data
@st.cache_data(ttl=300) # Cache for 5 mins to prevent rate limits, extracting only dicts/dfs
def get_stock_data(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    hist = stock.history(period="2y")
    return info, hist

def safe_format(val, is_pct=False, is_currency=False, curr_symbol=""):
    if val is None or str(val).lower() == "nan":
        return "N/A"
    try:
        val = float(val)
        if is_pct:
            return f"{val * 100:.2f}%"
        if is_currency:
            if val >= 1e12:
                return f"{curr_symbol}{val/1e12:.2f}T"
            elif val >= 1e9:
                return f"{curr_symbol}{val/1e9:.2f}B"
            elif val >= 1e6:
                return f"{curr_symbol}{val/1e6:.2f}M"
            return f"{curr_symbol}{val:.2f}"
        return f"{val:.2f}"
    except:
        return "N/A"

try:
    with st.spinner(f"Fetching market data for {ticker_symbol}..."):
        info, hist_raw = get_stock_data(ticker_symbol)
    
    if hist_raw.empty:
        st.error(f"Data currently unavailable for this ticker ({ticker_symbol}). Please select a different stock or check market status.")
    else:
        hist = hist_raw.copy()
        # Current Price and Delta
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        delta = current_price - prev_close
        delta_percent = (delta / prev_close) * 100
        currency = info.get('currency', '$')
        
        # Hero Strip
        st.title(f"{info.get('shortName', selected_stock_display)} ({ticker_symbol})")
        col1, _ = st.columns([1, 3])
        with col1:
            st.metric(label="Live Price", value=f"{currency} {current_price:.2f}", delta=f"{delta:.2f} ({delta_percent:.2f}%)")
        
        st.markdown("---")
        
        # Fundamental Analysis Matrix (3-Column Layout)
        st.markdown("### Fundamental Analysis Matrix")
        
        c1, c2, c3 = st.columns(3)
        
        with c1:
            st.markdown("#### Valuation")
            st.metric("P/E Ratio (Trailing)", safe_format(info.get('trailingPE')))
            st.metric("Market Cap", safe_format(info.get('marketCap'), is_currency=True, curr_symbol=currency))
            st.metric("Price-to-Book (P/B)", safe_format(info.get('priceToBook')))
            
        with c2:
            st.markdown("#### Solvency")
            st.metric("Debt-to-Equity Ratio", safe_format(info.get('debtToEquity')))
            st.metric("Current Ratio", safe_format(info.get('currentRatio')))
            st.metric("Quick Ratio", safe_format(info.get('quickRatio')))
            
        with c3:
            st.markdown("#### Efficiency")
            st.metric("Return on Equity (ROE)", safe_format(info.get('returnOnEquity'), is_pct=True))
            st.metric("Net Profit Margin", safe_format(info.get('profitMargins'), is_pct=True))
            st.metric("Dividend Yield", safe_format(info.get('dividendYield'), is_pct=True))
            
        st.markdown("*Note: Missing ratios indicate data is unavailable for this international stock. Contact Dishika for detailed offline analysis.*")

        st.markdown("---")

        # Dual-Chart Visualization
        st.markdown("### Advanced Technical Visualizations")
        chart1, chart2 = st.columns(2)
        
        # Chart 1: Historical Fluctuation (1-Year view, but we have 2-year data. Let's plot 1 year)
        with chart1:
            st.markdown("#### Historical Fluctuation & 50-Day SMA")
            hist_1y = hist.tail(252).copy()
            hist_1y['SMA50'] = hist_1y['Close'].rolling(window=50).mean()

            fig1 = go.Figure()
            fig1.add_trace(go.Candlestick(x=hist_1y.index, open=hist_1y['Open'], high=hist_1y['High'], low=hist_1y['Low'], close=hist_1y['Close'], name='OHLC'))
            fig1.add_trace(go.Scatter(x=hist_1y.index, y=hist_1y['SMA50'], mode='lines', line=dict(color='#FFD700', width=2), name='50-Day SMA'))
            fig1.update_layout(template="plotly_dark", margin=dict(l=0, r=0, t=30, b=0), xaxis_rangeslider_visible=False, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig1, use_container_width=True)

        # Chart 2: 30-Day Future Prediction (Linear Regression on 2 years data)
        with chart2:
            st.markdown("#### 30-Day Future Prediction (ML Trend)")
            
            # Prepare data for ML
            hist_ml = hist.dropna(subset=['Close']).copy()
            hist_ml.reset_index(inplace=True)
            # Standardize date column name
            date_col = 'Date' if 'Date' in hist_ml.columns else ('Datetime' if 'Datetime' in hist_ml.columns else hist_ml.columns[0])
            
            hist_ml['Date_ordinal'] = pd.to_datetime(hist_ml[date_col]).map(datetime.toordinal)
            X = hist_ml[['Date_ordinal']]
            y = hist_ml['Close']
            
            # Train Linear Regression model
            model = LinearRegression()
            model.fit(X, y)
            
            # Generate future 30 days
            last_date = pd.to_datetime(hist_ml[date_col].iloc[-1])
            future_dates = [last_date + timedelta(days=i) for i in range(1, 31)]
            future_ordinals = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
            future_preds = model.predict(future_ordinals)
            
            # Create a dataframe for plotting the last 60 days + future 30 days for context
            hist_recent = hist_ml.tail(60)
            
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=hist_recent[date_col], y=hist_recent['Close'], mode='lines', name='Recent Close', line=dict(color='gray', width=2)))
            fig2.add_trace(go.Scatter(x=future_dates, y=future_preds, mode='lines', name='30-Day Projection', line=dict(color='#64FFDA', width=2, dash='dash')))
            fig2.update_layout(template="plotly_dark", margin=dict(l=0, r=0, t=30, b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig2, use_container_width=True)
            
        st.markdown("---")

        # Company Intelligence & Review
        st.markdown("### Company Intelligence & 12-Month Review")
        
        high_52w = hist_1y['High'].max()
        low_52w = hist_1y['Low'].min()
        returns = hist_1y['Close'].pct_change()
        volatility = returns.std() * np.sqrt(252) * 100
        
        col_ci1, col_ci2 = st.columns([2, 1])
        with col_ci1:
            st.markdown("#### Business Summary")
            st.write(info.get('longBusinessSummary', 'Business summary currently unavailable for this entity.'))
            st.markdown("#### 2025/2026 Strategic Context")
            st.write(f"Over the past 12 months, {info.get('shortName', selected_stock_display)} has navigated dynamic macro-environments. "
                     f"Pricing hit a peak of {currency} {high_52w:.2f} and a trough of {currency} {low_52w:.2f}. "
                     f"Whether capitalizing on M&A opportunities, leadership shifts, or adapting to 2025/2026 interest rate pivots, the entity maintained an annualized volatility of {volatility:.2f}%.")
            
        with col_ci2:
            st.markdown("#### Market Milestones")
            st.markdown(f"""
            - **52-Week High:** {currency} {high_52w:.2f}
            - **52-Week Low:** {currency} {low_52w:.2f}
            - **Volatility Peaks:** {volatility:.2f}%
            - **Beta:** {safe_format(info.get('beta'))}
            """)

except Exception as e:
    st.error("An unexpected error occurred. Please contact Dishika for detailed offline analysis or select a different ticker.")
    st.exception(e)

st.markdown("---")

# Lead Generation Module
st.header("Consult Dishika Agrawal (CFA L1, CA Finalist, B.COM)")
st.markdown("Professional strategy, auditing, and wealth management services.")

with st.form("lead_form"):
    col_form1, col_form2 = st.columns(2)
    with col_form1:
        lead_name = st.text_input("Name")
    with col_form2:
        lead_email = st.text_input("Email")
    
    services_list = [
        "Portfolio Management",
        "Tax Planning (CA)",
        "Financial Analysis (CFA)",
        "Audit",
        "Investment Strategy"
    ]
    selected_service = st.selectbox("Select Service", services_list)
    
    lead_inquiry = st.text_area("Inquiry Box", placeholder="Please describe your financial query or goals.")
    
    submit_lead = st.form_submit_button("Submit Request", type="primary", use_container_width=True)
    
    if submit_lead:
        if lead_name and lead_email and lead_inquiry:
            try:
                append_lead(lead_name, lead_email, selected_service, lead_inquiry)
                st.success("Thank you! Your request has been successfully recorded in leads.xlsx.")
            except PermissionError as pe:
                st.error(str(pe))
            except Exception as e:
                st.error(f"Failed to submit lead. Error: {str(e)}")
        else:
            st.warning("Please fill out Name, Email, and Inquiry Box before submitting.")
