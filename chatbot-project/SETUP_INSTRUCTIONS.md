# Setup Instructions - MUST READ BEFORE RUNNING

## ⚠️ Important: First-Time Setup Required

Before running the chatbot for the first time, you **MUST** train the classifier with the new embedding model.

### Step-by-Step Setup:

#### 1. Make sure you're in the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

#### 2. Install/upgrade dependencies (if needed):

```powershell
pip install -r requirements.txt --upgrade
```

#### 3. **REQUIRED:** Train the classifier with new embeddings:

```powershell
python src/classifier.py
```

**This will:**

- Download the new `all-mpnet-base-v2` model (~420MB) - first time only
- Generate embeddings for your FAQ database
- Train the Isolation Forest classifier
- Save the model to `models/isolation_forest_emb.pkl`

**Expected output:**

```
============================================================
Training Isolation Forest Classifier
============================================================

1. Loading knowledge base...
2. Loading embedding model...
3. Encoding questions...
4. Training Isolation Forest...
5. Saving model...

✓ Isolation Forest trained and saved successfully!
============================================================
```

#### 4. Now you can run the chatbot:

```powershell
python app.py
```

---

## Why This Step is Required

The enhanced chatbot uses a better embedding model (`all-mpnet-base-v2` instead of `all-MiniLM-L6-v2`). This means:

- The old classifier model is incompatible
- You must retrain with the new embeddings
- This only needs to be done once (or when FAQ database changes)

---

## Quick Commands

```powershell
# Full setup from scratch:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/classifier.py
python app.py

# If you get import errors:
pip install sentence-transformers --upgrade
pip install scikit-learn pandas numpy

# To test everything:
python test_setup.py
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'sentence_transformers'"

→ Run: `pip install sentence-transformers`

### "FileNotFoundError: isolation_forest_emb.pkl"

→ Run: `python src/classifier.py` first

### "ModuleNotFoundError: No module named 'search_engine'"

→ Fixed! The imports have been corrected.

### Downloads taking too long

→ First run downloads ~500MB of models. Be patient, it's one-time only.

---

## What's Next?

After setup completes:

1. Run `python app.py` to use the chatbot
2. Type `verbose` to see decision-making process
3. Type `quit` to exit
4. Edit `src/config.py` to tune thresholds

Enjoy your enhanced chatbot! 🚀
