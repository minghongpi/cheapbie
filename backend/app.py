from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from backend.agent import find_cheap_tickets
from backend.models import SearchResponse

app = FastAPI(title="Cheapbie")

class QueryRequest(BaseModel):
    query: str

@app.post("/api/search", response_model=SearchResponse)
async def search_flights(req: QueryRequest):
    try:
        return await find_cheap_tickets(req.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8" />
      <title>Cheapbie — Cheap Baby Flight Finder</title>
      <style>
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 780px; margin: 40px auto; padding: 0 20px; background: #0f1115; color: #eaecef; }
        h1 { color: #ffd166; margin-bottom: 4px; }
        p.sub { color: #9aa4b2; margin-top: 0; }
        .bar { display: flex; gap: 10px; margin: 20px 0; }
        input { flex: 1; padding: 12px; border-radius: 8px; border: 1px solid #2d333b; background: #161b22; color: #fff; font-size: 15px; }
        button { padding: 12px 20px; border-radius: 8px; border: none; background: #ffd166; color: #111; font-weight: 600; cursor: pointer; }
        button:disabled { opacity: 0.5; }
        .card { background: #161b22; border: 1px solid #2d333b; border-radius: 10px; padding: 16px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }
        .badge { background: #06d6a0; color: #081c15; font-size: 12px; font-weight: 700; padding: 3px 8px; border-radius: 999px; margin-left: 8px; }
        .price { font-size: 24px; font-weight: 700; color: #ffd166; }
        .meta { color: #9aa4b2; font-size: 14px; margin-top: 4px; }
      </style>
    </head>
    <body>
      <h1>🐥 Cheapbie</h1>
      <p class="sub">Your tiny flight-deal hunter (cheap baby!)</p>
      <div class="bar">
        <input id="q" value="Cheapest flight from Seattle to Tokyo on 2027-02-15 returning 2027-02-24" />
        <button id="btn" onclick="runSearch()">Hunt Deals</button>
      </div>
      <p id="summary" style="color:#cbd5e1;"></p>
      <div id="results"></div>
      <script>
        async function runSearch() {
          const btn = document.getElementById('btn');
          const q = document.getElementById('q').value;
          btn.disabled = true;
          document.getElementById('summary').textContent = 'Hunting down baby-sized fares...';
          document.getElementById('results').innerHTML = '';
          try {
            const res = await fetch('/api/search', {
              method: 'POST',
              headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({query: q})
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Search failed');
            document.getElementById('summary').textContent = data.summary;
            document.getElementById('results').innerHTML = data.deals.map(d => `
              <div class="card">
                <div>
                  <strong>${d.airline}</strong> (${d.origin} → ${d.destination})
                  <span class="badge">${d.deal_badge}</span>
                  <div class="meta">${d.depart_date}${d.return_date ? ' → ' + d.return_date : ''} • ${d.stops === 0 ? 'Nonstop' : d.stops + ' stop(s)'} • ${d.duration}</div>
                  <div class="meta">${d.booking_hint}</div>
                </div>
                <div class="price">$${d.price_usd}</div>
              </div>
            `).join('');
          } catch (e) {
            document.getElementById('summary').textContent = 'Error: ' + e.message;
          } finally {
            btn.disabled = false;
          }
        }
      </script>
    </body>
    </html>
    """
