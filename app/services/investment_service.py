from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/investment", tags=["Investment"])

# Indian Stock API Helper
def call_stock_api(endpoint, params=None):
    headers = {
        'x-api-key': 'sk-live-JvOJOWi6bPQChYHiVwk2TunCSx9l0uWw8VE6nMKY',
        'Content-Type': 'application/json'
    }
    url = f"https://stock.indianapi.in/{endpoint}"
    
    try:
        logger.info(f"Calling stock API: {url}")
        response = requests.get(url, headers=headers, params=params, timeout=10)
        logger.info(f"Stock API response status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            logger.info(f"Stock API data received: {len(str(data))} characters")
            return data
        return None
    except Exception as e:
        logger.error(f"Stock API error: {e}")
        return None

def get_market_insights(query):
    """Get live market data only when specifically requested"""
    query_lower = query.lower()
    
    # Match more flexible phrases
    if any(word in query_lower for word in ['trending', 'trends', 'latest trends', 'current trends', 'market trends', 'trending stocks', 'top gainers', 'show me']):
        return call_stock_api('trending')
    elif any(word in query_lower for word in ['latest news', 'market news', 'current news', 'news about', 'stock news']):
        return call_stock_api('news')
    elif 'ipo' in query_lower:
        return call_stock_api('ipo')
    elif any(word in query_lower for word in ['gold price', 'silver price', 'commodities']):
        return call_stock_api('commodities')
    elif any(word in query_lower for word in ['mutual fund', 'best funds', 'top funds']):
        return call_stock_api('mutual_funds')
    elif 'nse' in query_lower:
        return call_stock_api('NSE_most_active')
    elif 'bse' in query_lower:
        return call_stock_api('BSE_most_active')
    elif any(word in query_lower for word in ['price shock', 'biggest movers', 'top movers']):
        return call_stock_api('price_shockers')
    
    # Check for specific stock names
    stock_names = ['reliance', 'tcs', 'hdfc', 'infosys', 'sbi', 'icici', 'bajaj', 'maruti']
    if any(stock in query_lower for stock in stock_names):
        return call_stock_api('stock', {'name': next(stock for stock in stock_names if stock in query_lower)})
    
    return None

class InvestmentChatRequest(BaseModel):
    query: str
    user_type: str = "general"
    model: str = "ollama"
    session_id: Optional[str] = None
    customer_context: Optional[dict] = None

class InvestmentChatResponse(BaseModel):
    response: str
    model_used: str
    has_stock_data: bool = False
    
    model_config = {'protected_namespaces': ()}

def call_ollama_api(prompt):
    """Call Ollama local API with qwen2.5:1b model"""
    try:
        response = requests.post('http://localhost:11434/api/generate', 
            json={
                'model': 'llama3.2:1b',
                'prompt': prompt,
                'stream': False,
                'options': {
                    'num_predict': 300,
                    'temperature': 0.2
                }
            },
            timeout=60
        )
        if response.status_code == 200:
            return response.json().get('response', '').strip()
        return None
    except Exception as e:
        logger.error(f"Ollama API error: {e}")
        return None

@router.post("/chat", response_model=InvestmentChatResponse)
async def investment_chat(request: InvestmentChatRequest):
    """Investment chat using Ollama qwen2.5:1b model"""
    try:
        # Check if query is financial and get live data only when needed
        financial_keywords = ['stock', 'share', 'invest', 'trading', 'market', 'mutual fund', 'sip', 'portfolio', 'nse', 'bse']
        is_financial = any(keyword in request.query.lower() for keyword in financial_keywords)
        
        # Check if query needs live data - be more flexible with matching
        needs_live_data = any(phrase in request.query.lower() for phrase in [
            'trending stocks', 'trending', 'trends', 'latest trends', 'current trends', 'market trends', 
            'latest news', 'market news', 'current news', 'news about', 'stock news',
            'gold price', 'silver price', 'nse active', 'bse active', 'price shock', 
            'top gainers', 'top losers', 'market today', 'stock today', 'current market',
            'reliance price', 'tcs price', 'hdfc price', 'infosys price', 'sbi price', 'show me'
        ])
        if needs_live_data:
            logger.info(f"Fetching live market data for query: {request.query}")
            market_data = get_market_insights(request.query)
            logger.info(f"Market data received: {bool(market_data)}")
        else:
            logger.info(f"No live data needed for query: {request.query}")
            market_data = None
        
        if is_financial:
            customer_info = ""
            if request.customer_context:
                customer_info = f"Customer: {request.customer_context.get('name', 'User')} (₹{request.customer_context.get('income', 0):,}/month). "
            
            market_context = ""
            if market_data:
                logger.info(f"Including market data in prompt")
                market_context = f"\n\nCurrent Market Data: {str(market_data)[:400]}"
            else:
                logger.info(f"No market data to include")
            
            prompt = f"""{customer_info}You are an investment assistant. Based on LIVE Indian stock market data, provide factual analysis:

Query: {request.query}

LIVE MARKET DATA: {str(market_data)[:1000]}

IMPORTANT RULES:
- Use ONLY the live data provided above
- Do NOT make up any prices, percentages, or company names
- If data shows trending stocks, mention actual companies and their real performance
- If data shows news, summarize actual news headlines
- Provide investment guidance suitable for ₹75,000 monthly income
- Be helpful and informative about Indian markets

Analyze the actual data and provide factual insights."""
        else:
            prompt = f"""You are a professional assistant. Continue the conversation naturally:

{request.query}

Provide a helpful, contextually relevant response."""
        
        response = call_ollama_api(prompt)
        
        if response:
            return InvestmentChatResponse(
                response=response,
                model_used="ollama-llama3.2:1b",
                has_stock_data=bool(market_data)
            )
        else:
            return InvestmentChatResponse(
                response="AI service temporarily unavailable. Please ensure Ollama is running with llama3.2:1b model.",
                model_used="error",
                has_stock_data=False
            )
            
    except Exception as e:
        logger.error(f"Investment chat error: {e}")
        return InvestmentChatResponse(
            response="Investment service connection failed.",
            model_used="error",
            has_stock_data=False
        )

@router.get("/test-stock-api")
async def test_stock_api():
    """Test stock API connection"""
    try:
        data = call_stock_api('trending')
        return {"status": "success", "data": data}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@router.get("/health")
async def health_check():
    """Check if Ollama is running"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            return {"status": "healthy", "ollama_server": "running"}
        else:
            return {"status": "unhealthy", "ollama_server": "error"}
    except:
        return {"status": "unhealthy", "ollama_server": "not_running"}