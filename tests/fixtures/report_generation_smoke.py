"""Intentionally unsafe fixture for testing security reports; do not call."""

import ast


def evaluate_untrusted_expression(expression):
    return ast.literal_eval(expression)