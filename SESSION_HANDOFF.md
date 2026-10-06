# SafeOmniAMP - Session Handoff

## Current Objective

Continue development of SafeOmniAMP - a peptide safety analysis web application that:
- Evaluates peptide sequences for safety using multiple prediction tools
- Provides intersection visualization of tool predictions
- Calculates overall safety scores

## What Has Been Implemented

### Backend (`backend/app.py`)
- Flask application with API endpoint `/analyze` for peptide analysis
- Calls 5 prediction tools:
  1. **HemoPI2** (via `/home/labpc17c/anaconda3/envs/hemopi2310/bin/hemopi2_classification`)
  2. **AMPlify** (via `/home/labpc17c/anaconda3/envs/amplify_env/bin/AMPlify`)
  3. **MACREL** (via `/home/labpc17c/anaconda3/envs/macrel_env/bin/macrel`)
  4. **ToxiPep** (uses Python library with fallback logic)
  5. **ToxinPred3** (via `/home/labpc17c/anaconda3/envs/toxinpred3_env/bin/toxinpred3`)
- Parses output from each tool
- Calculates safety scores (SAFE ≥80%, CONDITIONALLY SAFE 50-79%, NOT SAFE <50%)
- Returns JSON results with tool-specific predictions and percentages

### Frontend (JavaScript)
- `static/js/main.js`:
  - `analyzeSequence()` - captures user input and calls backend API
  - `displayResults()` - displays summary cards with counts
  - `displayPeptides()` - shows detailed peptide analysis with tool results
  - Tool result display includes percentages for:
    - HemoPI2: Non-Hemolytic (%) / Hemolytic (%)
    - AMPlify: Amp (%) / nonAmp (%)
    - MACREL: Amp (%) / nonAmp (%) / Non-Hemolytic (%)
    - ToxiPep: toxicity percentages
    - ToxinPred3: toxicity score

### Templates
- `templates/index.html` - main page with upload form and results section
- Includes logos (CIIMAR, University of Porto)
- Footer with author info: **Mena Khalaf**, mkhalaf@ciimar.up.pt

### Static Assets
- `static/css/style.css` - styling for the application
- `static/images/` - logos (ciimar_logo_sem_fundo_0.png, university-of-porto-logo-png_seeklogo-403978.png)

## Important Decisions & Constraints

### Tool Environments
The application uses multiple conda environments due to tool dependencies:
- **hemopi2310** - HemoPI2 environment
- **amplify_env** - AMPlify environment  
- **macrel_env** - MACREL environment
- **toxinpred3_env** - ToxinPred3 environment
- **website_env** - Flask + dependencies (attempted but not fully working)

### Server Requirements
- Flask development server on port **5000**
- Server must run in background (not as a subprocess) - issue: background processes stop when command completes

## Project Structure

```
safeomniamp/
├── backend/
│   └── app.py                # Flask application
├── templates/
│   └── index.html            # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css         # Styles
│   ├── js/
│   │   └── main.js           # Frontend JavaScript
│   └── images/               # Logos
├── uploads/                  # Upload directory (auto-created)
├── requirements.txt          # Dependencies
├── README.md                 # Documentation
└── SESSION_HANDOFF.md        # This file
```

## Server Configuration

### Running the Server
```bash
cd /home/labpc17c/safeomniamp
python backend/app.py
```

### Port
- **5000** (http://localhost:5000)

### Starting the Server in Background
```bash
# Using nohup
nohup python backend/app.py > /tmp/flask.log 2>&1 &

# Using screen (recommended)
screen -dmS safeomniamp bash -c "cd /home/labpc17c/safeomniamp && python backend/app.py; exec bash"
```

## Bugs Encountered & Fixes

### 1. HemoPI2 File Not Found
**Cause**: Output was being written to wrong location or with wrong filename
**Fix**: Updated glob to find files by modification time (latest first):
```python
files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
```

### 2. ToxinPred3 ImportError
**Cause**: transformers version incompatibility in website_env
**Fix**: Switched back to hemopi2310 environment which has correct dependencies

### 3. Empty Tool Results
**Cause**: Backend parsing found old files from previous runs instead of recent ones
**Fix**: Sort files by modification time to use the most recent

### 4. Server Stops When Command Finishes
**Cause**: Background processes lose connection to terminal
**Fix**: Use `nohup` or `screen` to keep process alive

## What's Currently Working

### ✅ Backend API
- `/analyze` endpoint working
- Tool calls execute successfully
- JSON response with all tool results returned

### ✅ Frontend Display
- Upload form working
- Results section shows with proper styling
- Tool percentages display correctly

### ✅ Tool Outputs
- HemoPI2: Non-Hemolytic (100.0%), Hemolytic (0.0%)
- AMPlify: Amp (percentage), nonAmp (percentage)
- MACREL: Amp (%), nonAmp (%), Non-Hemolytic (%)
- ToxiPep: Toxicity percentages
- ToxinPred3: toxicity scores

## What's NOT Working

### ❌ Server Persistence
The Flask server starts correctly but background processes terminate when the terminal session ends or commands complete. This requires manual re-launch after each session.

## Exact Next Steps

### For Current Session Continuation:
1. **Start the server** in background:
   ```bash
   cd /home/labpc17c/safeomniamp
   nohup python backend/app.py > /tmp/flask.log 2>&1 &
   ```
   OR
   ```bash
   screen -dmS safeomniamp bash -c "cd /home/labpc17c/safeomniamp && python backend/app.py; exec bash"
   ```

2. **Test the API**:
   ```bash
   curl -s -X POST http://127.0.0.1:5000/analyze -H "Content-Type: application/json" -d '{"sequence": "AAAA"}'
   ```

3. **Verify in browser**:
   Open http://localhost:5000
   - Check logos display
   - Enter a test sequence
   - Click Analyze
   - Verify all tool percentages show correctly

### When Server Stops (After Next Session):
1. Kill any previous processes:
   ```bash
   pkill -f "python backend/app.py"
   ```

2. Restart the server using one of the methods above

3. Refresh browser to see any frontend changes

## Must NOT Be Changed

### Critical Files
- `backend/app.py` - Backend logic
- `static/js/main.js` - Frontend JavaScript
- `templates/index.html` - Main template

### Configuration
- **DO NOT** change the tool paths
- **DO NOT** change the port (5000)
- **DO NOT** change the JSON response structure (breaks frontend)
- **DO NOT** change the safety score thresholds (80%, 50-79%, <50%)

### Environment Paths
- HemoPI2: `/home/labpc17c/anaconda3/envs/hemopi2310/bin/hemopi2_classification`
- AMPlify: `/home/labpc17c/anaconda3/envs/amplify_env/bin/AMPlify`
- MACREL: `/home/labpc17c/anaconda3/envs/macrel_env/bin/macrel`
- ToxinPred3: `/home/labpc17c/anaconda3/envs/toxinpred3_env/bin/toxinpred3`

## Testing Commands

```bash
# Start server
cd /home/labpc17c/safeomniamp && python backend/app.py &

# Test API
curl -s -X POST http://127.0.0.1:5000/analyze -H "Content-Type: application/json" -d '{"sequence": "AAAA"}'

# View server logs
tail -f /tmp/flask.log

# Kill server
pkill -f "python backend/app.py"
```

## Author & Contact

**Mena Khalaf**  
📧 mkhalaf@ciimar.up.pt  
🔗 https://www.linkedin.com/in/mena-khalaf-66a0bb193/
