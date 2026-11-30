"""Intentionally unsafe fixture for testing security reports; do not call."""


def evaluate_untrusted_expression(expression):
    return eval(expression)