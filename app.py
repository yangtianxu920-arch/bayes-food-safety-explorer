# app.py
# Interactive Bayes' Theorem Explorer for Food Safety Testing
# CS 5002 final project, Tancy Yang
#
# Run with:  streamlit run app.py

import matplotlib.pyplot as plt
import streamlit as st

import bayes
import charts
from presets import PRESETS, CUSTOM, RAPID_SENSITIVITY, RAPID_SPECIFICITY

BATCH_SIZE = 1000


def number(value):
    # Show a probability as a decimal inside a formula.
    return "{:.4f}".format(value)


def percent(value):
    return charts.percent(value)


def apply_preset():
    # Runs when the user picks a scenario. It moves the sliders.
    name = st.session_state.preset
    if name == CUSTOM:
        return
    preset = PRESETS[name]
    st.session_state.prevalence = preset["prevalence"]
    st.session_state.sensitivity = preset["sensitivity"]
    st.session_state.specificity = preset["specificity"]
    st.session_state.second = preset["second"]
    st.session_state.sensitivity2 = RAPID_SENSITIVITY
    st.session_state.specificity2 = RAPID_SPECIFICITY


def mark_custom():
    # Runs when the user moves a slider. The values no longer match a preset.
    st.session_state.preset = CUSTOM


def show_figure(fig):
    st.pyplot(fig)
    plt.close(fig)


def set_up_state():
    # Starting values for the first time the page loads.
    if "preset" not in st.session_state:
        st.session_state.preset = "Routine screening"
        st.session_state.compare = False
        st.session_state.sensitivity_b = 99.0
        st.session_state.specificity_b = 99.5
        apply_preset()


def sidebar():
    st.sidebar.header("Scenario")
    names = []
    for name in PRESETS:
        names.append(name)
    names.append(CUSTOM)
    st.sidebar.selectbox("Preset", names, key="preset",
                         on_change=apply_preset)
    if st.session_state.preset != CUSTOM:
        st.sidebar.caption(PRESETS[st.session_state.preset]["story"])

    st.sidebar.header("Inputs")
    st.sidebar.slider("Prevalence, P(C)", 0.1, 99.9, step=0.1,
                      format="%.1f%%", key="prevalence",
                      on_change=mark_custom,
                      help="How often a sample is really contaminated, "
                           "before any test. This is the prior.")
    st.sidebar.slider("Sensitivity, P(+ | C)", 50.0, 100.0, step=0.1,
                      format="%.1f%%", key="sensitivity",
                      on_change=mark_custom,
                      help="How often the test is positive when the sample "
                           "is contaminated.")
    st.sidebar.slider("Specificity, P(- | not C)", 50.0, 100.0, step=0.1,
                      format="%.1f%%", key="specificity",
                      on_change=mark_custom,
                      help="How often the test is negative when the sample "
                           "is clean.")

    st.sidebar.header("Second test")
    st.sidebar.checkbox("Run a second test after a positive", key="second",
                        on_change=mark_custom)
    if st.session_state.second:
        st.sidebar.slider("Second test sensitivity", 50.0, 100.0, step=0.1,
                          format="%.1f%%", key="sensitivity2",
                          on_change=mark_custom)
        st.sidebar.slider("Second test specificity", 50.0, 100.0, step=0.1,
                          format="%.1f%%", key="specificity2",
                          on_change=mark_custom)


def bayes_formula(prior, sensitivity, specificity):
    # Write Bayes' Theorem three times: symbols, numbers, answer.
    false_positive_rate = 1 - specificity
    answer = bayes.posterior_positive(prior, sensitivity, specificity)
    st.latex(r"P(C \mid +) = \frac{P(+ \mid C)\,P(C)}"
             r"{P(+ \mid C)\,P(C) + P(+ \mid \neg C)\,P(\neg C)}")
    st.latex(r"= \frac{" + number(sensitivity) + r" \times "
             + number(prior) + r"}{" + number(sensitivity) + r" \times "
             + number(prior) + " + " + number(false_positive_rate)
             + r" \times " + number(1 - prior) + "}")
    if answer is None:
        st.latex(r"= \text{undefined, because } P(+) = 0")
    else:
        st.latex("= " + number(answer) + r" \approx "
                 + percent(answer).replace("%", r"\%"))


def result_tab(prevalence, sensitivity, specificity):
    after_positive = bayes.posterior_positive(prevalence, sensitivity,
                                              specificity)
    after_negative = bayes.posterior_negative(prevalence, sensitivity,
                                              specificity)
    p_positive = bayes.probability_positive(prevalence, sensitivity,
                                            specificity)

    left, right = st.columns(2)
    left.metric("Contaminated, given a positive test: P(C | +)",
                percent(after_positive))
    right.metric("Clean, given a negative test: P(not C | -)",
                 percent(after_negative))

    if after_positive is not None:
        if after_positive < 0.5:
            st.warning("A positive result is more likely to be a false "
                       "alarm than a real contamination. Out of all positive "
                       "samples, only " + percent(after_positive)
                       + " are contaminated. This is the base rate fallacy: "
                       "the test is accurate, but contamination is so rare "
                       "that false positives outnumber true positives.")
        else:
            st.success("A positive result probably means real "
                       "contamination. Out of all positive samples, "
                       + percent(after_positive) + " are contaminated.")

    st.subheader("Bayes' Theorem with your numbers")
    st.write("C means the sample is contaminated. + means the test is "
             "positive.")
    bayes_formula(prevalence, sensitivity, specificity)

    st.subheader("The denominator: law of total probability")
    st.write("A positive test can happen in two ways: the sample is "
             "contaminated and the test catches it, or the sample is clean "
             "and the test is wrong. These two events are disjoint, so "
             "their probabilities add.")
    st.latex(r"P(+) = P(+ \mid C)\,P(C) + P(+ \mid \neg C)\,P(\neg C) = "
             + number(p_positive))

    st.subheader("After a negative test")
    false_negative_rate = 1 - sensitivity
    st.latex(r"P(\neg C \mid -) = \frac{P(- \mid \neg C)\,P(\neg C)}"
             r"{P(- \mid \neg C)\,P(\neg C) + P(- \mid C)\,P(C)}")
    st.latex(r"= \frac{" + number(specificity) + r" \times "
             + number(1 - prevalence) + r"}{" + number(specificity)
             + r" \times " + number(1 - prevalence) + " + "
             + number(false_negative_rate) + r" \times "
             + number(prevalence) + "}")
    if after_negative is None:
        st.latex(r"= \text{undefined, because } P(-) = 0")
    else:
        st.latex("= " + number(after_negative) + r" \approx "
                 + percent(after_negative).replace("%", r"\%"))


def grid_tab(prevalence, sensitivity, specificity):
    counts = bayes.batch_counts(prevalence, sensitivity, specificity,
                                BATCH_SIZE)
    st.write("Think of a batch of 1,000 samples as a finite sample space. "
             "Every sample falls into exactly one of four disjoint groups.")
    show_figure(charts.icon_grid(counts))

    positives = counts["TP"] + counts["FP"]
    negatives = counts["FN"] + counts["TN"]
    contaminated = counts["TP"] + counts["FN"]
    clean = counts["FP"] + counts["TN"]

    st.subheader("2 x 2 table")
    table = (
        "| | Test + | Test - | Total |\n"
        "|---|---|---|---|\n"
        "| **Contaminated** | " + str(counts["TP"]) + " (TP) | "
        + str(counts["FN"]) + " (FN) | " + str(contaminated) + " |\n"
        "| **Clean** | " + str(counts["FP"]) + " (FP) | "
        + str(counts["TN"]) + " (TN) | " + str(clean) + " |\n"
        "| **Total** | " + str(positives) + " | " + str(negatives)
        + " | " + str(BATCH_SIZE) + " |\n"
    )
    st.markdown(table)

    st.subheader("Counting instead of the formula")
    if positives > 0:
        share = counts["TP"] / positives
        st.write("Look only at the " + str(positives) + " positive samples. "
                 + str(counts["TP"]) + " of them are contaminated, so "
                 "P(C | +) is about " + str(counts["TP"]) + " / "
                 + str(positives) + " = " + percent(share) + ".")
    else:
        st.write("No sample in this batch tests positive.")
    exact = bayes.posterior_positive(prevalence, sensitivity, specificity)
    st.caption("The counts are rounded to whole samples, so this can differ "
               "a little from the exact answer, " + percent(exact) + ".")


def tree_tab(prevalence, sensitivity, specificity):
    st.write("Multiply along a path to get the probability at its end. "
             "Add the two paths that end in a positive test to get P(+). "
             "That sum is the law of total probability.")
    show_figure(charts.probability_tree(prevalence, sensitivity,
                                        specificity))
    st.write("Bayes' Theorem is then one division: the path through "
             "Contaminated and Test + divided by all paths that end in "
             "Test +.")
    st.latex(r"P(C \mid +) = \frac{TP}{TP + FP}")


def second_tab(prevalence, sensitivity, specificity):
    if not st.session_state.second:
        st.info("Tick 'Run a second test after a positive' in the sidebar, "
                "or pick the 'Second confirming test' preset.")
        return
    sensitivity2 = st.session_state.sensitivity2 / 100
    specificity2 = st.session_state.specificity2 / 100
    first, second = bayes.second_test(prevalence, sensitivity, specificity,
                                      sensitivity2, specificity2)
    if first is None or second is None:
        st.write("A positive result cannot happen with these settings.")
        return

    st.write("The sample tested positive once. Before the second test, our "
             "belief is no longer the prevalence. It is the answer from the "
             "first test. That posterior becomes the new prior.")
    one, two, three = st.columns(3)
    one.metric("Before any test", percent(prevalence))
    two.metric("After 1st positive", percent(first))
    three.metric("After 2nd positive", percent(second))

    st.subheader("Step 1: first test, prior = prevalence")
    bayes_formula(prevalence, sensitivity, specificity)
    st.subheader("Step 2: second test, prior = result of step 1")
    bayes_formula(first, sensitivity2, specificity2)
    st.caption("This assumes the two tests make their mistakes "
               "independently. If both tests fail for the same reason, the "
               "second positive is worth less than shown here.")


def curve_tab(prevalence, sensitivity, specificity):
    st.write("The same test gives very different answers at different "
             "prevalence values. The red dot is the current setting.")
    st.checkbox("Compare with a second test method (Method B)",
                key="compare")
    if st.session_state.compare:
        left, right = st.columns(2)
        left.slider("Method B sensitivity", 50.0, 100.0, step=0.1,
                    format="%.1f%%", key="sensitivity_b")
        right.slider("Method B specificity", 50.0, 100.0, step=0.1,
                     format="%.1f%%", key="specificity_b")
        sensitivity_b = st.session_state.sensitivity_b / 100
        specificity_b = st.session_state.specificity_b / 100
        show_figure(charts.prevalence_chart(prevalence, sensitivity,
                                            specificity, sensitivity_b,
                                            specificity_b))
        a = bayes.posterior_positive(prevalence, sensitivity, specificity)
        b = bayes.posterior_positive(prevalence, sensitivity_b,
                                     specificity_b)
        st.write("At the current prevalence of " + percent(prevalence)
                 + ": Method A gives P(C | +) = " + percent(a)
                 + " and Method B gives " + percent(b) + ".")
        st.caption("Try it: raising specificity helps much more than "
                   "raising sensitivity when contamination is rare.")
    else:
        show_figure(charts.prevalence_chart(prevalence, sensitivity,
                                            specificity))


def about_tab():
    st.markdown(
        "**What this is.** A food plant tests samples for pathogens such as "
        "*Salmonella* and *Listeria monocytogenes*. A positive result feels "
        "like proof, but it is only evidence. Bayes' Theorem tells us how "
        "much that evidence should change our belief.\n\n"
        "**The three inputs.**\n"
        "- *Prevalence* P(C): how common contamination is before testing.\n"
        "- *Sensitivity* P(+ | C): how often the test catches a "
        "contaminated sample.\n"
        "- *Specificity* P(- | not C): how often the test clears a clean "
        "sample.\n\n"
        "**Discrete math used.** Finite sample space, disjoint events, "
        "conditional probability, the law of total probability, and Bayes' "
        "Theorem.\n\n"
        "**References.**\n"
        "1. Luchansky, J. B., et al. (2017). Survey for *Listeria "
        "monocytogenes* in and on ready-to-eat foods from retail "
        "establishments in the United States (2010 through 2013). *Journal "
        "of Food Protection*, 80(6), 903-921.\n"
        "2. USDA Food Safety and Inspection Service. FSIS Directive "
        "10250.2, Performance Standards: Salmonella Verification Program "
        "for Raw Poultry Products.\n"
        "3. Fachmann, M. S. R., et al. (2017). Detection of *Salmonella "
        "enterica* in meat in less than 5 hours by a low-cost and noncomplex "
        "sample preparation method. *Applied and Environmental "
        "Microbiology*, 83(5). https://doi.org/10.1128/AEM.03151-16\n\n"
        "The preset numbers are for teaching. They are not a guide for real "
        "food safety decisions."
    )


def main():
    st.set_page_config(page_title="Bayes' Theorem Explorer",
                       layout="wide")
    set_up_state()
    st.title("Bayes' Theorem Explorer for Food Safety Testing")
    st.write("A sample tests positive for a pathogen. How likely is it "
             "that the food is really contaminated? Move the sliders on "
             "the left to find out.")
    sidebar()

    # The sliders use percentages. The math uses probabilities.
    prevalence = st.session_state.prevalence / 100
    sensitivity = st.session_state.sensitivity / 100
    specificity = st.session_state.specificity / 100

    tabs = st.tabs(["Result", "1,000 samples", "Probability tree",
                    "Second test", "All prevalences", "About"])
    with tabs[0]:
        result_tab(prevalence, sensitivity, specificity)
    with tabs[1]:
        grid_tab(prevalence, sensitivity, specificity)
    with tabs[2]:
        tree_tab(prevalence, sensitivity, specificity)
    with tabs[3]:
        second_tab(prevalence, sensitivity, specificity)
    with tabs[4]:
        curve_tab(prevalence, sensitivity, specificity)
    with tabs[5]:
        about_tab()


main()
