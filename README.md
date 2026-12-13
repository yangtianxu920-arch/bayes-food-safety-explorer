# Interactive Bayes' Theorem Explorer for Food Safety Testing

CS 5002, Fall 2026, Dr. Alan Jamieson. Final project by Tancy Yang.

Live app: [ADD STREAMLIT LINK]

A food plant tests a sample for a pathogen and the result is positive. How
likely is it that the food is really contaminated? This app answers that
question with Bayes' Theorem. You set three numbers with sliders and the page
shows the answer as a formula, as a batch of 1,000 samples, and as a
probability tree.

## How to run it

You need Python 3.9 or newer.

```
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

To run the tests:

```
python -m unittest test_bayes
```

## Files

| File | What it does |
|---|---|
| `app.py` | The Streamlit page: sliders, tabs, and text |
| `bayes.py` | The math. No interface code, so it can be tested alone |
| `charts.py` | The Matplotlib figures: icon grid, probability tree, prevalence chart |
| `presets.py` | The three preset scenarios and their values |
| `test_bayes.py` | 20 unit tests for `bayes.py`, with hand-checked values |
| `requirements.txt` | The two packages the app needs |

## How to use the app

1. Pick a preset in the sidebar, or move the three sliders yourself.
2. **Result** shows the two answers and fills Bayes' Theorem in with your
   numbers.
3. **1,000 samples** shows a batch of 1,000 samples colored by outcome, with a
   2 x 2 table.
4. **Probability tree** shows the law of total probability.
5. **Second test** shows Bayesian updating. Turn it on in the sidebar.
6. **All prevalences** shows the answer for every prevalence, and can compare
   two test methods.

## The math

Events:

- C: the sample is contaminated. not C: the sample is clean.
- +: the test is positive. -: the test is negative.

Inputs:

- Prevalence = P(C). This is the prior.
- Sensitivity = P(+ | C).
- Specificity = P(- | not C). So the false positive rate is
  P(+ | not C) = 1 - specificity.

**Sample space.** Every sample is in exactly one of four disjoint events:

| | Test + | Test - |
|---|---|---|
| Contaminated | TP = P(C) P(+ \| C) | FN = P(C) P(- \| C) |
| Clean | FP = P(not C) P(+ \| not C) | TN = P(not C) P(- \| not C) |

The four probabilities add up to 1.

**Law of total probability.** A positive test happens in two disjoint ways:

```
P(+) = P(+ | C) P(C) + P(+ | not C) P(not C)
```

**Bayes' Theorem.**

```
             P(+ | C) P(C)
P(C | +) = -----------------
                 P(+)

                 P(- | not C) P(not C)
P(not C | -) = -------------------------
                        P(-)
```

**Bayesian updating.** After one positive test, P(C | +) becomes the new
prior. A second positive test is then put through the same formula. This
assumes the two tests make their mistakes independently.

## Worked examples

All three use the same test: sensitivity 95.1 %, specificity 97.9 %.

### 1. Routine screening (prevalence 0.4 %)

```
P(+)     = 0.951 x 0.004 + 0.021 x 0.996
         = 0.003804 + 0.020916
         = 0.024720

P(C | +) = 0.003804 / 0.024720
         = 0.1539, about 15.4 %
```

In a batch of 1,000 samples: 4 are contaminated and the test catches all 4.
996 are clean, and 21 of them test positive anyway. So 25 samples are
positive and only 4 of them are contaminated. Counting gives 4 / 25 = 16 %,
close to the exact 15.4 % (the counts are rounded to whole samples).

This is the base rate fallacy. The test is right more than 95 % of the time,
but a positive result is still wrong about 85 % of the time, because clean
samples are so much more common than contaminated ones.

A negative result is very trustworthy here:

```
P(not C | -) = 0.979 x 0.996 / (0.979 x 0.996 + 0.049 x 0.004)
             = 0.975084 / 0.975280
             = 0.9998, about 99.98 %
```

### 2. Outbreak investigation (prevalence 25 %)

```
P(+)     = 0.951 x 0.25 + 0.021 x 0.75
         = 0.237750 + 0.015750
         = 0.253500

P(C | +) = 0.237750 / 0.253500
         = 0.9379, about 93.8 %
```

Same test, very different answer. The only thing that changed is the prior.

### 3. Second confirming test

Start from example 1. The sample tested positive, so the prior for the
second test is 0.1539 instead of 0.004.

```
P(C | +, +) = 0.951 x 0.1539 / (0.951 x 0.1539 + 0.021 x 0.8461)
            = 0.14634 / (0.14634 + 0.01777)
            = 0.8917, about 89.2 %
```

One positive moved the belief from 0.4 % to 15.4 %. A second positive moved
it to 89.2 %.

## Where the preset numbers come from

- **Prevalence 0.4 %, routine screening.** A survey of ready-to-eat foods
  from U.S. retail stores isolated *Listeria monocytogenes* from 102 of
  27,389 samples, which is 0.37 % [1]. The app rounds this to 0.4 %.
- **Prevalence 25 %, outbreak investigation.** This is an assumed prior for a
  product that is already under suspicion. It is set to the highest share of
  *Salmonella*-positive samples that FSIS accepts for raw comminuted chicken,
  13 of 52 samples [2].
- **Sensitivity 95.1 % and specificity 97.9 %.** These were reported for a
  real-time PCR method for *Salmonella* in pork meat, compared with the
  culture reference method [3]. The app uses them as a typical rapid test in
  all three presets, including the *Listeria* one. A real lab would use the
  values from its own validated method.

The presets are for teaching. They are not a guide for real food safety
decisions.

## References

1. Luchansky, J. B., Chen, Y., Porto-Fett, A. C. S., et al. (2017). Survey
   for *Listeria monocytogenes* in and on ready-to-eat foods from retail
   establishments in the United States (2010 through 2013): assessing
   potential changes of pathogen prevalence and levels in a decade. *Journal
   of Food Protection*, 80(6), 903-921.
2. U.S. Department of Agriculture, Food Safety and Inspection Service. FSIS
   Directive 10250.2: Performance Standards: Salmonella Verification Program
   for Raw Poultry Products.
   https://www.fsis.usda.gov/policy/fsis-directives/10250.2
3. Fachmann, M. S. R., Löfström, C., Hoorfar, J., Hansen, F., Christensen,
   J., Mansdal, S., & Josefsen, M. H. (2017). Detection of *Salmonella
   enterica* in meat in less than 5 hours by a low-cost and noncomplex sample
   preparation method. *Applied and Environmental Microbiology*, 83(5),
   e03151-16. https://doi.org/10.1128/AEM.03151-16
4. Streamlit documentation. https://docs.streamlit.io
5. Matplotlib documentation. https://matplotlib.org
