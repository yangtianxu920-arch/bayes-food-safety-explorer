# bayes.py
# The math for the Bayes' Theorem Explorer.
# Every function here works with probabilities between 0 and 1.
# This file has no user interface code, so it is easy to test.

# Event names used in the comments:
#   C     = the sample is contaminated
#   not C = the sample is clean
#   +     = the test is positive
#   -     = the test is negative
#
#   prevalence  = P(C)
#   sensitivity = P(+ | C)
#   specificity = P(- | not C)


def check_probability(value, name):
    # A probability must be a number from 0 to 1.
    if value < 0 or value > 1:
        raise ValueError(name + " must be between 0 and 1")


def check_inputs(prevalence, sensitivity, specificity):
    check_probability(prevalence, "prevalence")
    check_probability(sensitivity, "sensitivity")
    check_probability(specificity, "specificity")


def joint_probabilities(prevalence, sensitivity, specificity):
    # Split the sample space into four disjoint events.
    # Each one is a product along one path of the probability tree.
    check_inputs(prevalence, sensitivity, specificity)
    clean = 1 - prevalence
    result = {}
    # P(C and +) = P(C) * P(+ | C)
    result["TP"] = prevalence * sensitivity
    # P(C and -) = P(C) * P(- | C)
    result["FN"] = prevalence * (1 - sensitivity)
    # P(not C and +) = P(not C) * P(+ | not C)
    result["FP"] = clean * (1 - specificity)
    # P(not C and -) = P(not C) * P(- | not C)
    result["TN"] = clean * specificity
    return result


def probability_positive(prevalence, sensitivity, specificity):
    # Law of total probability:
    # P(+) = P(+ | C) P(C) + P(+ | not C) P(not C)
    joint = joint_probabilities(prevalence, sensitivity, specificity)
    return joint["TP"] + joint["FP"]


def probability_negative(prevalence, sensitivity, specificity):
    # P(-) = P(- | C) P(C) + P(- | not C) P(not C)
    joint = joint_probabilities(prevalence, sensitivity, specificity)
    return joint["FN"] + joint["TN"]


def posterior_positive(prevalence, sensitivity, specificity):
    # Bayes' Theorem:
    # P(C | +) = P(+ | C) P(C) / P(+)
    # Returns None when a positive result can never happen.
    joint = joint_probabilities(prevalence, sensitivity, specificity)
    p_positive = joint["TP"] + joint["FP"]
    if p_positive == 0:
        return None
    return joint["TP"] / p_positive


def posterior_negative(prevalence, sensitivity, specificity):
    # Bayes' Theorem for a negative result:
    # P(not C | -) = P(- | not C) P(not C) / P(-)
    # Returns None when a negative result can never happen.
    joint = joint_probabilities(prevalence, sensitivity, specificity)
    p_negative = joint["FN"] + joint["TN"]
    if p_negative == 0:
        return None
    return joint["TN"] / p_negative


def batch_counts(prevalence, sensitivity, specificity, total=1000):
    # Turn the four probabilities into whole numbers of samples.
    # The four counts always add up to total.
    # Method: round every count down, then give the leftover samples
    # to the groups that lost the largest fraction.
    joint = joint_probabilities(prevalence, sensitivity, specificity)
    names = ["TP", "FN", "FP", "TN"]
    counts = {}
    fractions = {}
    used = 0
    for name in names:
        exact = joint[name] * total
        counts[name] = int(exact)
        fractions[name] = exact - counts[name]
        used = used + counts[name]
    leftover = total - used
    while leftover > 0:
        best = names[0]
        for name in names:
            if fractions[name] > fractions[best]:
                best = name
        counts[best] = counts[best] + 1
        fractions[best] = -1
        leftover = leftover - 1
    return counts


def second_test(prevalence, first_sensitivity, first_specificity,
                second_sensitivity, second_specificity):
    # Bayesian updating with two positive results in a row.
    # The posterior after the first test becomes the prior for the second.
    # This assumes the two tests make their mistakes independently.
    after_first = posterior_positive(prevalence, first_sensitivity,
                                     first_specificity)
    if after_first is None:
        return None, None
    after_second = posterior_positive(after_first, second_sensitivity,
                                      second_specificity)
    return after_first, after_second


def posterior_curve(sensitivity, specificity, steps=200):
    # P(C | +) for many prevalence values from 0.1 % to 100 %.
    # The values are spaced evenly on a log scale, because the
    # interesting changes happen at small prevalence.
    # Used to draw the chart of results across all prevalence values.
    prevalences = []
    posteriors = []
    for i in range(steps + 1):
        prevalence = 0.001 * 1000 ** (i / steps)
        if prevalence > 1:
            prevalence = 1.0
        value = posterior_positive(prevalence, sensitivity, specificity)
        if value is not None:
            prevalences.append(prevalence)
            posteriors.append(value)
    return prevalences, posteriors
