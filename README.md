# SafeOmniAMP

A comprehensive peptide safety analysis platform that evaluates peptide safety using multiple prediction tools with intersection visualization.

## Features

- **Upload FASTA files** or enter peptide sequences directly
- **Multi-tool analysis**: HemoPI2, Toxipep, ToxisPred3, MAcrel, Amplify
- **Safety scoring**: Overall safety assessment with visual indicators
- **Intersection visualization**: See overlap results across different tools
- **Detailed analysis**: Peptide-by-peptide breakdown

## Installation

```bash
cd safeomniamp
pip install -r requirements.txt
```

## Usage

```bash
python backend/app.py
```

Then open your browser to `http://localhost:5000`

## Author

**Mena Khalaf** - Developer and Author  
📧 mkhalaf@ciimar.up.pt  
🔗 [LinkedIn](https://www.linkedin.com/in/mena-khalaf-66a0bb193/)

## License

This project is open source and available for academic use.

## How It Works

1. Users upload FASTA files or enter peptide sequences
2. Backend analyzes sequences using multiple safety prediction tools
3. Results are displayed with overall safety scores and intersections
4. Users can download results as JSON

## Safety Criteria

- **SAFE**: ≥80% of tools rate as safe
- **CONDITIONALLY SAFE**: 50-79% of tools rate as safe  
- **NOT SAFE**: <50% of tools rate as safe
