# Interactive Bayes' Theorem Explorer for Food Safety Testing

CS 5002, Fall 2026, Dr. Alan Jamieson. Final project by Tancy Yang.

Live app: https://bayes-food-safety-explorer.streamlit.app

A food sample tests positive for a pathogen. How likely is it that the food
is really contaminated? This app answers that with Bayes' Theorem. You set
three numbers with sliders and see the answer as a formula, as a batch of
1,000 samples, and as a probability tree.

## How to run it

You need Python 3.9 or newer.

```
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. To run the tests:

```
python -m unittest test_bayes
```

## Files

| File | What it does |
|---|---|
| `app.py` | The Streamlit page: sliders, tabs, and text |
| `bayes.py` | The math, with no interface code |
| `charts.py` | The Matplotlib figures |
| `presets.py` | The three preset scenarios |
| `test_bayes.py` | 20 unit tests for `bayes.py` |

## How to use the app

Pick a preset in the sidebar, or move the sliders yourself. Then look at the
tabs:

| Tab | What it shows |
|---|---|
| Result | The two answers, with Bayes' Theorem filled in with your numbers |
| 1,000 samples | A batch of 1,000 samples colored by outcome, and a 2 x 2 table |
| Probability tree | The law of total probability |
| Second test | Bayesian updating. Turn it on in the sidebar |
| All prevalences | The answer for every prevalence. Can compare two tests |

## The math

C means the sample is contaminated. + means the test is positive.

| Input | Meaning |
|---|---|
| Prevalence | P(C), the prior |
| Sensitivity | P(+ \| C) |
| Specificity | P(- \| not C), so P(+ \| not C) = 1 - specificity |

Law of total probability:

```
P(+) = P(+ | C) P(C) + P(+ | not C) P(not C)
```

Bayes' Theorem:

```
P(C | +)     = P(+ | C) P(C) / P(+)
P(not C | -) = P(- | not C) P(not C) / P(-)
```

Bayesian updating: after one positive test, P(C | +) becomes the new prior
for the second test. This assumes the two tests make their mistakes
independently.

## Worked examples

All three use the same test: sensitivity 95.1 %, specificity 97.9 %.

**1. Routine screening, prevalence 0.4 %**

```
P(+)     = 0.951 x 0.004 + 0.021 x 0.996 = 0.024720
P(C | +) = 0.003804 / 0.024720 = 0.1539, about 15.4 %
```

In 1,000 samples, 4 are contaminated and all 4 test positive. 21 clean
samples also test positive. So only 4 of 25 positives are real. This is the
base rate fallacy: clean samples are so common that their false positives
outnumber the true positives.

**2. Outbreak investigation, prevalence 25 %**

```
P(+)     = 0.951 x 0.25 + 0.021 x 0.75 = 0.253500
P(C | +) = 0.237750 / 0.253500 = 0.9379, about 93.8 %
```

Same test, very different answer. Only the prior changed.

**3. Second confirming test**

The prior is now 0.1539, the answer from example 1.

```
P(C | +, +) = 0.951 x 0.1539 / (0.951 x 0.1539 + 0.021 x 0.8461)
            = 0.8917, about 89.2 %
```

## Where the preset numbers come from

- **Prevalence 0.4 %.** *Listeria monocytogenes* was found in 102 of 27,389
  ready-to-eat food samples from U.S. retail stores, which is 0.37 % [1].
- **Prevalence 25 %.** An assumed prior for a product already under
  suspicion. It matches the highest share of *Salmonella*-positive samples
  FSIS accepts for raw comminuted chicken, 13 of 52 [2].
- **Sensitivity 95.1 %, specificity 97.9 %.** Reported for a real-time PCR
  method for *Salmonella* in pork [3]. The app uses it as a typical rapid
  test in all three presets.

The presets are for teaching, not for real food safety decisions.

## References

1. Luchansky, J. B., Chen, Y., Porto-Fett, A. C. S., et al. (2017). Survey
   for *Listeria monocytogenes* in and on ready-to-eat foods from retail
   establishments in the United States (2010 through 2013). *Journal of Food
   Protection*, 80(6), 903-921.
2. USDA Food Safety and Inspection Service. FSIS Directive 10250.2:
   Performance Standards: Salmonella Verification Program for Raw Poultry
   Products. https://www.fsis.usda.gov/policy/fsis-directives/10250.2
3. Fachmann, M. S. R., Löfström, C., Hoorfar, J., et al. (2017). Detection
   of *Salmonella enterica* in meat in less than 5 hours by a low-cost and
   noncomplex sample preparation method. *Applied and Environmental
   Microbiology*, 83(5), e03151-16. https://doi.org/10.1128/AEM.03151-16
4. Streamlit documentation. https://docs.streamlit.io
5. Matplotlib documentation. https://matplotlib.org
