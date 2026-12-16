# Typing vs. Handwriting in Lectures

Does typing lecture notes lead to higher short-term quiz scores than writing by hand? This project reanalyzes participant-level data from a randomized note-taking experiment by Urry et al. (2021).

**Levon Gevorgyan, Hasmik Sahakyan, and Elen Antapyan**
IESM 324 Applied Statistics for Engineers · American University of Armenia · Fall 2026
Instructor: Dr. Ashot Abrahamyan

[Final report](report.pdf) · [Data dictionary](data/README.md) · [Statistical methods](docs/methods.md) · [Figures](visualizations/README.md) · [Full results](results/README.md)

## Study design

The dataset includes 142 participants: 68 typed notes on a laptop and 74 wrote by hand. Each participant watched one of five recorded talks and took a quiz after approximately 30 minutes without reviewing their notes. The primary outcome was the overall quiz score on a 0–100 scale.

The analysis uses a two-sided Welch t-test for the primary comparison and linear regression with lecture indicators and HC3 robust standard errors to assess the effect of accounting for lecture. Exploratory question-type comparisons preserve the pairing of factual and conceptual scores within participants.

## Results

Overall mean scores were **68.19 for typing** and **66.20 for handwriting**.

| Overall-score comparison | Typing minus handwriting | 95% confidence interval | Two-sided p-value |
| --- | ---: | ---: | ---: |
| Unadjusted (Welch) | +1.99 points | −3.43 to +7.41 | 0.469 |
| Adjusted for lecture (HC3) | +1.65 points | −3.43 to +6.73 | 0.524 |

The intervals allow an advantage for either method. The study provides limited evidence for recommending one method on the basis of short-term quiz performance. Equivalence, delayed retention, and performance after reviewing notes remain open questions.

![Mean score differences and 95% confidence intervals for the overall and exploratory comparisons](visualizations/04_mean_difference_intervals.png)

## Reproduce the analysis

Use Python 3.11 or later. From the repository root:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis/analyze.py
python analysis/validate.py
~~~

The analysis reads the included CSV and regenerates the numerical results and figures. The validator independently checks the primary Welch result, the lecture-adjusted estimate, and the figures. To generate a supplementary walkthrough, run <code>python analysis/build_report.py</code> after the analysis. It writes local PDF and HTML files under <code>reports/</code>.

| Path | Contents |
| --- | --- |
| [report.pdf](report.pdf) | Final course report |
| [data/](data/) | Public participant data, provenance, and variable definitions |
| [analysis/](analysis/) | Analysis, validation, and supplementary report generation scripts |
| [results/](results/) | Full-precision statistical tables and data audit |
| [visualizations/](visualizations/) | Figures in PNG and SVG formats |
| [docs/](docs/) | Methods, course mapping, and project history |

## Sources and license

- **Study:** Urry, H. L., et al. (2021). [*Don't Ditch the Laptop Just Yet*](https://doi.org/10.1177/0956797620965541). *Psychological Science*, 32(3), 326–339.
- **Dataset:** [afex::laptop_urry](https://singmann.r-universe.dev/afex/doc/manual.html#laptop_urry). Group counts follow the study's Methods section and the packaged participant records.
- **License:** The original project code is available under the [MIT License](LICENSE). See [NOTICE.md](NOTICE.md) for the scope, third-party attribution, and AI assistance disclosure.
