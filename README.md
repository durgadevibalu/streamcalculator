# SmartCalc - Streamlit Calculator

A multi-mode calculator web application built entirely with native Streamlit widgets and Material icons.

## Features

- **Basic Calculator:** Addition (`+`), subtraction (`-`), multiplication (`x`), division (`/`), decimal numbers, positive/negative sign toggle, backspace (`DEL`), and clear (`AC`).
- **Scientific Calculator:** Square (`x^2`), cube (`x^3`), square root (`sqrt(x)`), reciprocal (`1/x`), power (`x^y`), modulus (`mod`), floor division (`//`), and absolute value (`|x|`).
- **Percentage Calculator:**
  - Percentage of a number (`X% of Y`)
  - Percentage increase or decrease (`Change from X to Y`)
  - Ratio percentage (`X is what % of Y`)
  - Direct **Send Result to Calculator** action
- **Calculation History:** Session-persisted history log with timestamps, a **Reuse** button to load any previous result back into the calculator, and a **Clear History** button.
- **Error Handling:** Handles division/modulo/floor-division/reciprocal by zero, negative square roots, non-real power results, overflow, and invalid numeric inputs.

## Project Structure

- `app.py` — Complete Streamlit application
- `requirements.txt` — Python dependencies
- `.gitignore` — Git ignore rules for Python and virtual environments

## Getting Started

1. **Clone the repository:**
   ```bash
   git clone https://github.com/durgadevibalu/streamcalculator.git
   cd streamcalculator
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```
   Or on Windows:
   ```powershell
   python -m streamlit run app.py
   ```

4. Open the local URL shown in the terminal (by default `http://localhost:8501`).
