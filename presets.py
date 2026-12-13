# presets.py
# The preset scenarios. Values are percentages (0 to 100).
# The sources are listed in README.md under "References".

# Test accuracy used in the presets.
# A real-time PCR method for Salmonella in meat was compared with the
# culture reference method: sensitivity 95.1 %, specificity 97.9 %
# (Fachmann et al., 2017). It stands in here for a typical rapid test.
RAPID_SENSITIVITY = 95.1
RAPID_SPECIFICITY = 97.9

PRESETS = {
    "Routine screening": {
        "prevalence": 0.4,
        "sensitivity": RAPID_SENSITIVITY,
        "specificity": RAPID_SPECIFICITY,
        "second": False,
        "story": "Routine testing of ready-to-eat food for Listeria "
                 "monocytogenes. A U.S. retail survey found the pathogen in "
                 "102 of 27,389 samples, about 0.4 % (Luchansky et al., "
                 "2017). Contamination is rare, so most positives are false "
                 "alarms.",
    },
    "Outbreak investigation": {
        "prevalence": 25.0,
        "sensitivity": RAPID_SENSITIVITY,
        "specificity": RAPID_SPECIFICITY,
        "second": False,
        "story": "Testing raw ground chicken that is already under "
                 "suspicion for Salmonella. The prior is set to 25 %, the "
                 "highest share of positive samples that FSIS accepts for "
                 "this product (FSIS Directive 10250.2). With a high prior, "
                 "a positive result is very convincing.",
    },
    "Second confirming test": {
        "prevalence": 0.4,
        "sensitivity": RAPID_SENSITIVITY,
        "specificity": RAPID_SPECIFICITY,
        "second": True,
        "story": "The routine screening sample tested positive, so the lab "
                 "runs a second test. The answer from the first test becomes "
                 "the new prior. This is Bayesian updating.",
    },
}

CUSTOM = "Custom"
