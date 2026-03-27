# Trading System - API Requirements & Free Tier Availability

## Summary Table

| API | Purpose | Free Tier | Student/GitHub Offer | Link |
|-----|---------|-----------|---------------------|------|
| **Zerodha (KiteConnect)** | Stock trading, position management | ❌ NO | ❌ NO | https://kite.trade/apps |
| **NewsAPI** | News monitoring & sentiment analysis | ✅ YES (100/day) | ✅ STUDENT: 250/day | https://newsapi.org |
| **Finnhub** | Financial data & stock info | ✅ YES (60 calls/min) | ❓ Check | https://finnhub.io |
| **Anthropic Claude** | AI analysis & trend detection | ❌ NO (Limited free trial: $5) | ✅ YES (GitHub Copilot with student/pro) | https://console.anthropic.com |
| **GitHub Token (Azure AI)** | AI inference via Azure | ✅ YES (Free GitHub Models) | ✅ YES (All GitHub users) | https://github.com/settings/tokens |
| **yfinance** | Historical stock data | ✅ YES (No limitations) | ✅ YES (Open source) | https://pypi.org/project/yfinance/ |

---

## 1. **Zerodha KiteConnect** (REQUIRED - Paid)
- **Purpose**: Real-time trading, order placement, position management
- **Pricing**: Flat ₹0-20 per trade + brokerage
- **Free Tier**: ❌ None - must open demat account
- **GitHub/Student**: ❌ None
- **Worth It?**: Yes, cheapest broker for intraday in India
- **Signup**: https://kite.trade/apps

---

## 2. **NewsAPI** ⭐ FREE OPTION
- **Purpose**: Financial news monitoring
- **Free Tier**: ✅ 100 requests/day
- **Student Tier**: ✅ 250 requests/day (enter .edu email)
- **API Docs**: https://newsapi.org/docs
- **Signup**: https://newsapi.org
- **How to Get Student Plan**:
  1. Sign up with your college email (.edu, .ac.in, etc)
  2. Verify email
  3. Get 250 requests/day (2.5x free tier)

---

## 3. **Finnhub** ⭐ FREE OPTION
- **Purpose**: Stock data, company info, market sentiment
- **Free Tier**: ✅ 60 API calls/minute (150,000/month)
- **Premium**: $9.99/month for real-time data
- **Student Tier**: ❓ Check official website
- **API Docs**: https://finnhub.io/docs/api
- **Signup**: https://finnhub.io
- **Enough For**: Intraday screening perfectly

---

## 4. **Anthropic Claude** (PAID - But Good Alternative)
- **Purpose**: AI analysis, trend detection, trade recommendations
- **Pricing**: 
  - $0.50 per 1M input tokens
  - $1.50 per 1M output tokens
- **Free Trial**: ✅ $5 free credits (limited)
- **Student/GitHub**: 
  - ✅ GitHub Copilot ($0-4/month for students)
  - ✅ Can use GitHub API for limited Claude access
- **Signup**: https://console.anthropic.com
- **Problem**: Free trial runs out quickly

---

## 5. **GitHub Token + Azure AI Models** ⭐⭐⭐ BEST FREE OPTION
- **Purpose**: AI inference (GPT-4, Claude alternatives)
- **Pricing**: ✅ **COMPLETELY FREE**
- **Models Available**: 
  - `gpt-4` (via models.inference.ai.azure.com)
  - `claude-3.5-sonnet`
  - Others
- **Rate Limits**: Reasonable free limits
- **How to Use**:
  1. Get GitHub token: https://github.com/settings/tokens
  2. Set `GITHUB_TOKEN` in .env
  3. Use endpoint: `https://models.inference.ai.azure.com`
- **API Examples**: https://github.com/marketplace/models
- **✅ RECOMMENDED**: Use this instead of Anthropic API

---

## 6. **yfinance** ⭐ FREE OPTION
- **Purpose**: Historical OHLC data, technical analysis
- **Pricing**: Open source, completely free
- **Rate Limits**: Unlimited (reasonable usage)
- **Used For**: Chart analysis, backtesting
- **Installation**: Already in requirements.txt
- **GitHub**: https://github.com/ranaroussi/yfinance

---

## Recommended FREE Setup (Total Cost: $0)

### Configuration for Minimum Cost:

```ini
# .env file (FREE tier)

# 1. Trading (MUST HAVE - Only Paid Component)
ZERODHA_API_KEY=your_api_key
ZERODHA_USERID=userid
ZERODHA_PASSWORD=password
ZERODHA_ACCESS_TOKEN=token

# 2. News (FREE + Student)
NEWSAPI_KEY=get_from_newsapi.org  # FREE: 100/day, STUDENT: 250/day

# 3. Financial Data (FREE)
FINNHUB_API_KEY=get_from_finnhub.io  # FREE: 60 calls/min

# 4. AI Analysis (FREE - via GitHub)
GITHUB_TOKEN=your_github_token  # Get from https://github.com/settings/tokens

# 5. Capital
TRADING_CAPITAL=1300
```

### Cost Breakdown:
- **Zerodha**: ₹0 account, ₹20-50 per trade (intraday brokerage)
- **APIs**: $0 (all free)
- **AI**: $0 (GitHub free tier)
- **Total Monthly**: ₹100-300 (only trading costs)

---

## GitHub Student Benefits Available:

✅ **GitHub Student Pack** includes:
- GitHub Copilot Pro (free for 1 year)
- $100 Azure credits (can use for Claude API if needed)
- GitHub Models free access (recommended)

### Get GitHub Student Pack:
1. Go to: https://education.github.com/pack
2. Upload college ID/proof
3. Get approval (5 mins - 2 hours)
4. Access: Copilot Pro + Models free

---

## Step-by-Step to Get All APIs for FREE:

### 1️⃣ **NewsAPI** (2 min)
```
1. Go to https://newsapi.org
2. Sign up with .edu email or regular email
3. Copy API key
4. Add to .env: NEWSAPI_KEY=your_key
5. Student bonus: Email newsapi@newsapi.org with college ID for 250/day
```

### 2️⃣ **Finnhub** (2 min)
```
1. Go to https://finnhub.io
2. Sign up (free)
3. Copy API key
4. Add to .env: FINNHUB_API_KEY=your_key
```

### 3️⃣ **GitHub Token** (1 min)
```
1. Go to https://github.com/settings/tokens
2. Click "Generate new token"
3. Select scopes: repo, gist, user
4. Copy token
5. Add to .env: GITHUB_TOKEN=your_token
```

### 4️⃣ **Zerodha** (10-20 min account opening)
```
1. Go to https://kite.trade/signup
2. Open demat account
3. Get API key from apps section
4. Add credentials to .env
```

---

## Cost Comparison:

| Service | Monthly | Annual | Notes |
|---------|---------|--------|-------|
| **Zerodha (Trading Only)** | ₹100-300 | ₹1200-3600 | Per-trade brokerage |
| **NewsAPI Free** | $0 | $0 | 100 queries/day |
| **NewsAPI Student** | $0 | $0 | 250 queries/day |
| **Finnhub Free** | $0 | $0 | 60 calls/min |
| **Claude API** | $10-50 | $120-600 | ⚠️ Not recommended |
| **GitHub Models Free** | $0 | $0 | ✅ RECOMMENDED |
| **yfinance** | $0 | $0 | Open source |
| **TOTAL (FREE SETUP)** | **₹100-300** | **₹1200-3600** | Only trading costs |
| **TOTAL (Paid AI Setup)** | **₹500-1000** | **₹6000-12000** | With Claude API |

---

## Final Recommendation:

**✅ USE THIS SETUP (0 API Cost):**
1. **Zerodha** - Trading (only brokerage costs, ~₹20-50/trade)
2. **NewsAPI** - Free tier (100/day) or Student tier (250/day) ✅
3. **Finnhub** - Free tier (60 calls/minute) ✅
4. **GitHub Models** - Free Azure AI access ✅
5. **yfinance** - Free historical data ✅

**❌ AVOID (Not Needed):**
- Anthropic Claude paid API (use GitHub Models instead)
- Any premium data services (yfinance is enough)

---

## How to Apply for GitHub Student Pack:

1. **Requirements**: 
   - Active .edu email or proof of enrollment
   - GitHub account

2. **Steps**:
   ```
   1. Go to https://education.github.com/pack
   2. Click "Get Student Benefits"
   3. Sign in with GitHub
   4. Verify with .edu email
   5. Upload college ID/enrollment screenshot
   6. Wait 5 mins - 2 hours
   7. Get $100 Azure credits + Copilot Pro + Models access
   ```

3. **Benefits for Trading Bot**:
   - Free GitHub Models (better than free Claude)
   - Maybe $100 Azure credits (optional, not needed)
   - Copilot Pro for development

---

## References:
- GitHub Models: https://github.com/marketplace/models
- GitHub Education: https://education.github.com
- Azure AI Inference: https://aka.ms/github-models
