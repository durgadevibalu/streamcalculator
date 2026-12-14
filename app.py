"""SmartCalc - Professional Calculator Web Application.

A modern, multi-mode calculator built with Streamlit featuring distinct
Basic, Scientific, Percentage, and Calculation History modes.
"""

from datetime import datetime
import math
import streamlit as st

# Configure the Streamlit page
st.set_page_config(
    page_title="SmartCalc - Professional Calc",
    page_icon=":material/calculate:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Initialize Session State Variables
if "calc_mode" not in st.session_state:
    st.session_state["calc_mode"] = "Basic"
if "calc_mode_segmented" not in st.session_state:
    st.session_state["calc_mode_segmented"] = st.session_state["calc_mode"]
if "display" not in st.session_state:
    st.session_state["display"] = "0"
if "expression_trail" not in st.session_state:
    st.session_state["expression_trail"] = ""
if "first_operand" not in st.session_state:
    st.session_state["first_operand"] = None
if "pending_operator" not in st.session_state:
    st.session_state["pending_operator"] = None
if "new_input_start" not in st.session_state:
    st.session_state["new_input_start"] = True
if "history" not in st.session_state:
    st.session_state["history"] = []
if "error_message" not in st.session_state:
    st.session_state["error_message"] = None


# Helper Functions for Formatting and Parsing
def format_num(val):
    """Format numeric values cleanly, converting whole floats to ints and stripping precision artifacts."""
    if isinstance(val, int) and not isinstance(val, bool):
        try:
            return str(val)
        except ValueError as err:
            raise OverflowError("Result is too large to display.") from err
    if isinstance(val, float):
        if math.isinf(val) or math.isnan(val):
            return str(val)
        rounded = round(val, 10)
        if isinstance(rounded, int) or rounded.is_integer():
            return str(int(rounded))
        return f"{rounded:.10f}".rstrip("0").rstrip(".")
    return str(val)


def parse_display(val_str):
    """Safely parse display string to float or int."""
    try:
        cleaned = str(val_str).strip().rstrip("%")
        val = float(cleaned)
        if not math.isfinite(val):
            raise ValueError("Value is not a finite real number.")
        if val.is_integer():
            return int(val)
        return val
    except ValueError as err:
        raise ValueError(f"Invalid numeric input: {val_str}") from err


def load_value_into_calculator(val_str):
    """Load a result into Basic calculator display and queue a clean mode switch."""
    clean_val = str(val_str).strip().rstrip("%")
    st.session_state["display"] = clean_val
    st.session_state["expression_trail"] = ""
    st.session_state["first_operand"] = None
    st.session_state["pending_operator"] = None
    st.session_state["new_input_start"] = True
    st.session_state["error_message"] = None
    st.session_state["pending_mode_switch"] = "Basic"


# Calculator Operation Handlers
def append_digit(digit):
    """Append digit to active display."""
    st.session_state["error_message"] = None
    if st.session_state["new_input_start"] or st.session_state["display"] == "0":
        st.session_state["display"] = str(digit)
        st.session_state["new_input_start"] = False
    else:
        st.session_state["display"] += str(digit)


def append_decimal():
    """Append decimal point."""
    st.session_state["error_message"] = None
    if st.session_state["new_input_start"]:
        st.session_state["display"] = "0."
        st.session_state["new_input_start"] = False
    elif "." not in st.session_state["display"]:
        st.session_state["display"] += "."


def toggle_sign():
    """Toggle positive/negative sign."""
    st.session_state["error_message"] = None
    cur = st.session_state["display"]
    if cur == "0":
        return
    if cur.startswith("-"):
        st.session_state["display"] = cur[1:]
    else:
        st.session_state["display"] = "-" + cur


def backspace():
    """Backspace single character (DEL)."""
    st.session_state["error_message"] = None
    if not st.session_state["new_input_start"] and len(st.session_state["display"]) > 1:
        st.session_state["display"] = st.session_state["display"][:-1]
        if st.session_state["display"] == "-":
            st.session_state["display"] = "0"
            st.session_state["new_input_start"] = True
    else:
        st.session_state["display"] = "0"
        st.session_state["new_input_start"] = True


def clear_calculator():
    """Clear calculator state (AC)."""
    st.session_state["display"] = "0"
    st.session_state["expression_trail"] = ""
    st.session_state["first_operand"] = None
    st.session_state["pending_operator"] = None
    st.session_state["new_input_start"] = True
    st.session_state["error_message"] = None


def clear_history():
    """Clear all records from calculation history."""
    st.session_state["history"] = []


def add_history_entry(expression, result_str):
    """Add a calculation record to history."""
    now_str = datetime.now().strftime("%I:%M %p · %d %b %Y")
    st.session_state["history"].insert(
        0, {"expression": expression, "result": result_str, "time": now_str}
    )


def execute_binary_math(a, op, b):
    """Execute binary arithmetic operation."""
    if op == "+":
        return a + b
    elif op in ("-", "−"):
        return a - b
    elif op in ("×", "*"):
        return a * b
    elif op in ("÷", "/"):
        if b == 0:
            raise ZeroDivisionError("Division by zero is undefined.")
        return a / b
    elif op == "//":
        if b == 0:
            raise ZeroDivisionError("Cannot perform floor division by zero.")
        return a // b
    elif op in ("%", "mod"):
        if b == 0:
            raise ZeroDivisionError("Cannot perform modulo by zero.")
        return a % b
    elif op == "^":
        try:
            res = a**b
        except OverflowError:
            raise OverflowError("Result is too large to represent.")
        except ZeroDivisionError:
            raise ZeroDivisionError("Zero cannot be raised to a negative power.")
        if isinstance(res, complex):
            raise ValueError("Result is not a real number.")
        if not math.isfinite(res):
            raise OverflowError("Result is too large to represent.")
        return res
    else:
        raise ValueError(f"Unknown operator: {op}")


def set_binary_operator(op):
    """Set active binary operator."""
    st.session_state["error_message"] = None
    try:
        current_val = parse_display(st.session_state["display"])
    except ValueError as err:
        st.session_state["error_message"] = str(err)
        return

    if st.session_state["pending_operator"] is not None:
        if st.session_state["new_input_start"]:
            st.session_state["pending_operator"] = op
            st.session_state["expression_trail"] = (
                f"{format_num(st.session_state['first_operand'])} {op}"
            )
            return

        try:
            res = execute_binary_math(
                st.session_state["first_operand"],
                st.session_state["pending_operator"],
                current_val,
            )
            res_str = format_num(res)
            expr_str = f"{format_num(st.session_state['first_operand'])} {st.session_state['pending_operator']} {format_num(current_val)}"
            add_history_entry(expr_str, res_str)
            st.session_state["display"] = res_str
            st.session_state["first_operand"] = res
        except ZeroDivisionError as err:
            st.session_state["error_message"] = str(err)
            return
        except OverflowError as err:
            st.session_state["error_message"] = str(err)
            return
        except Exception as err:
            st.session_state["error_message"] = f"Calculation error: {err}"
            return
    else:
        st.session_state["first_operand"] = current_val

    st.session_state["pending_operator"] = op
    st.session_state["expression_trail"] = (
        f"{format_num(st.session_state['first_operand'])} {op}"
    )
    st.session_state["new_input_start"] = True


def calculate_equals():
    """Calculate final equals result."""
    st.session_state["error_message"] = None
    if (
        st.session_state["pending_operator"] is None
        or st.session_state["first_operand"] is None
    ):
        return

    try:
        second_operand = parse_display(st.session_state["display"])
    except ValueError as err:
        st.session_state["error_message"] = str(err)
        return
    op = st.session_state["pending_operator"]
    first = st.session_state["first_operand"]

    try:
        res = execute_binary_math(first, op, second_operand)
        res_str = format_num(res)
        expr_str = f"{format_num(first)} {op} {format_num(second_operand)}"
        add_history_entry(expr_str, res_str)
        st.session_state["display"] = res_str
        st.session_state["expression_trail"] = f"{expr_str} ="
        st.session_state["first_operand"] = None
        st.session_state["pending_operator"] = None
        st.session_state["new_input_start"] = True
    except ZeroDivisionError as err:
        st.session_state["error_message"] = str(err)
    except OverflowError as err:
        st.session_state["error_message"] = str(err)
    except Exception as err:
        st.session_state["error_message"] = f"Invalid calculation: {err}"


def calculate_unary(operation_type):
    """Execute immediate unary operations."""
    st.session_state["error_message"] = None
    try:
        val = parse_display(st.session_state["display"])
    except ValueError as err:
        st.session_state["error_message"] = str(err)
        return

    try:
        if operation_type == "square":
            res = val**2
            expr_str = f"({format_num(val)})²"
        elif operation_type == "cube":
            res = val**3
            expr_str = f"({format_num(val)})³"
        elif operation_type == "sqrt":
            if val < 0:
                st.session_state["error_message"] = (
                    "Invalid input: Square root of a negative number is undefined for real numbers."
                )
                return
            res = math.sqrt(val)
            expr_str = f"√({format_num(val)})"
        elif operation_type == "reciprocal":
            if val == 0:
                st.session_state["error_message"] = (
                    "Cannot calculate reciprocal of zero."
                )
                return
            res = 1 / val
            expr_str = f"1/({format_num(val)})"
        elif operation_type == "abs":
            res = abs(val)
            expr_str = f"|{format_num(val)}|"
        elif operation_type == "percent":
            if (
                st.session_state["pending_operator"] in ("+", "-", "−")
                and st.session_state["first_operand"] is not None
            ):
                res = (st.session_state["first_operand"] * val) / 100
                expr_str = f"{format_num(val)}% of {format_num(st.session_state['first_operand'])}"
            else:
                res = val / 100
                expr_str = f"{format_num(val)}%"
        else:
            return

        res_str = format_num(res)
        add_history_entry(expr_str, res_str)
        st.session_state["display"] = res_str
        st.session_state["expression_trail"] = f"{expr_str} ="
        st.session_state["new_input_start"] = True

    except OverflowError:
        st.session_state["error_message"] = "Result overflowed maximum numeric bounds."
    except Exception as err:
        st.session_state["error_message"] = f"Calculation error: {err}"


# Header using native Streamlit widgets and Material icons only
st.title(":material/calculate: SmartCalc", anchor=False)
st.caption("Your everyday calculation workspace")

# Apply any queued mode switch before instantiating the segmented control widget
if "pending_mode_switch" in st.session_state:
    target_mode = st.session_state.pop("pending_mode_switch")
    st.session_state["calc_mode"] = target_mode
    st.session_state["calc_mode_segmented"] = target_mode

# Mode Selection Bar
mode_choice = st.segmented_control(
    "Calculator Mode",
    options=["Basic", "Scientific", "Percentage", "Calculation History"],
    key="calc_mode_segmented",
    label_visibility="collapsed",
)
if mode_choice:
    st.session_state["calc_mode"] = mode_choice

st.divider()

# Display active error banner if set
if st.session_state["error_message"]:
    st.error(st.session_state["error_message"], icon=":material/error:")


# 1. BASIC MODE (Display ONLY the basic calculator interface)
if st.session_state["calc_mode"] == "Basic":
    _, center_col, _ = st.columns([1, 1.4, 1])

    with center_col:
        with st.container(border=True):
            # Display Screen
            expr_text = (
                st.session_state["expression_trail"]
                if st.session_state["expression_trail"]
                else "Basic Calculator"
            )
            st.caption(f":material/history: {expr_text}")
            st.metric(
                label="Current Value",
                value=st.session_state["display"],
                label_visibility="collapsed",
            )

        # Standard Basic Keypad (4 columns × 5 rows)
        # Row 1: AC | DEL | % | ÷
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        with r1c1:
            if st.button("AC", use_container_width=True, help="Clear calculator"):
                clear_calculator()
                st.rerun()
        with r1c2:
            if st.button("DEL", icon=":material/backspace:", use_container_width=True, help="Delete last digit"):
                backspace()
                st.rerun()
        with r1c3:
            if st.button("%", use_container_width=True, help="Percentage"):
                calculate_unary("percent")
                st.rerun()
        with r1c4:
            if st.button("÷", use_container_width=True, help="Division"):
                set_binary_operator("÷")
                st.rerun()

        # Row 2: 7 | 8 | 9 | ×
        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            if st.button("7", use_container_width=True):
                append_digit(7)
                st.rerun()
        with r2c2:
            if st.button("8", use_container_width=True):
                append_digit(8)
                st.rerun()
        with r2c3:
            if st.button("9", use_container_width=True):
                append_digit(9)
                st.rerun()
        with r2c4:
            if st.button("×", use_container_width=True, help="Multiplication"):
                set_binary_operator("×")
                st.rerun()

        # Row 3: 4 | 5 | 6 | −
        r3c1, r3c2, r3c3, r3c4 = st.columns(4)
        with r3c1:
            if st.button("4", use_container_width=True):
                append_digit(4)
                st.rerun()
        with r3c2:
            if st.button("5", use_container_width=True):
                append_digit(5)
                st.rerun()
        with r3c3:
            if st.button("6", use_container_width=True):
                append_digit(6)
                st.rerun()
        with r3c4:
            if st.button("−", use_container_width=True, help="Subtraction"):
                set_binary_operator("−")
                st.rerun()

        # Row 4: 1 | 2 | 3 | +
        r4c1, r4c2, r4c3, r4c4 = st.columns(4)
        with r4c1:
            if st.button("1", use_container_width=True):
                append_digit(1)
                st.rerun()
        with r4c2:
            if st.button("2", use_container_width=True):
                append_digit(2)
                st.rerun()
        with r4c3:
            if st.button("3", use_container_width=True):
                append_digit(3)
                st.rerun()
        with r4c4:
            if st.button("+", use_container_width=True, help="Addition"):
                set_binary_operator("+")
                st.rerun()

        # Row 5: ± | 0 | . | =
        r5c1, r5c2, r5c3, r5c4 = st.columns(4)
        with r5c1:
            if st.button("±", use_container_width=True, help="Toggle positive/negative sign"):
                toggle_sign()
                st.rerun()
        with r5c2:
            if st.button("0", use_container_width=True):
                append_digit(0)
                st.rerun()
        with r5c3:
            if st.button(".", use_container_width=True, help="Decimal point"):
                append_decimal()
                st.rerun()
        with r5c4:
            if st.button("=", type="primary", use_container_width=True, help="Calculate result"):
                calculate_equals()
                st.rerun()


# 2. SCIENTIFIC MODE (Display ONLY the scientific calculator interface)
elif st.session_state["calc_mode"] == "Scientific":
    _, center_col, _ = st.columns([1, 1.6, 1])

    with center_col:
        with st.container(border=True):
            # Display Screen
            expr_text = (
                st.session_state["expression_trail"]
                if st.session_state["expression_trail"]
                else "Scientific Calculator"
            )
            st.caption(f":material/science: {expr_text}")
            st.metric(
                label="Current Value",
                value=st.session_state["display"],
                label_visibility="collapsed",
            )

        # Scientific Operations (Row 1: x², x³, √x, 1/x)
        s1, s2, s3, s4 = st.columns(4)
        with s1:
            if st.button("x²", use_container_width=True, help="Square (x²)"):
                calculate_unary("square")
                st.rerun()
        with s2:
            if st.button("x³", use_container_width=True, help="Cube (x³)"):
                calculate_unary("cube")
                st.rerun()
        with s3:
            if st.button("√x", use_container_width=True, help="Square Root (√x)"):
                calculate_unary("sqrt")
                st.rerun()
        with s4:
            if st.button("1/x", use_container_width=True, help="Reciprocal (1/x)"):
                calculate_unary("reciprocal")
                st.rerun()

        # Scientific Operations (Row 2: xʸ, mod, //, |x|)
        s5, s6, s7, s8 = st.columns(4)
        with s5:
            if st.button("xʸ", use_container_width=True, help="Power (x^y)"):
                set_binary_operator("^")
                st.rerun()
        with s6:
            if st.button("mod", use_container_width=True, help="Modulus remainder (%)"):
                set_binary_operator("%")
                st.rerun()
        with s7:
            if st.button("//", use_container_width=True, help="Floor Division"):
                set_binary_operator("//")
                st.rerun()
        with s8:
            if st.button("|x|", use_container_width=True, help="Absolute Value (|x|)"):
                calculate_unary("abs")
                st.rerun()

        # Integrated Keypad Row 1: AC | DEL | % | ÷
        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        with r1c1:
            if st.button("AC", key="sci_ac", use_container_width=True, help="Clear calculator"):
                clear_calculator()
                st.rerun()
        with r1c2:
            if st.button("DEL", key="sci_del", icon=":material/backspace:", use_container_width=True, help="Delete last digit"):
                backspace()
                st.rerun()
        with r1c3:
            if st.button("%", key="sci_pct", use_container_width=True, help="Percentage"):
                calculate_unary("percent")
                st.rerun()
        with r1c4:
            if st.button("÷", key="sci_div", use_container_width=True, help="Division"):
                set_binary_operator("÷")
                st.rerun()

        # Integrated Keypad Row 2: 7 | 8 | 9 | ×
        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        with r2c1:
            if st.button("7", key="sci_7", use_container_width=True):
                append_digit(7)
                st.rerun()
        with r2c2:
            if st.button("8", key="sci_8", use_container_width=True):
                append_digit(8)
                st.rerun()
        with r2c3:
            if st.button("9", key="sci_9", use_container_width=True):
                append_digit(9)
                st.rerun()
        with r2c4:
            if st.button("×", key="sci_mul", use_container_width=True, help="Multiplication"):
                set_binary_operator("×")
                st.rerun()

        # Integrated Keypad Row 3: 4 | 5 | 6 | −
        r3c1, r3c2, r3c3, r3c4 = st.columns(4)
        with r3c1:
            if st.button("4", key="sci_4", use_container_width=True):
                append_digit(4)
                st.rerun()
        with r3c2:
            if st.button("5", key="sci_5", use_container_width=True):
                append_digit(5)
                st.rerun()
        with r3c3:
            if st.button("6", key="sci_6", use_container_width=True):
                append_digit(6)
                st.rerun()
        with r3c4:
            if st.button("−", key="sci_sub", use_container_width=True, help="Subtraction"):
                set_binary_operator("−")
                st.rerun()

        # Integrated Keypad Row 4: 1 | 2 | 3 | +
        r4c1, r4c2, r4c3, r4c4 = st.columns(4)
        with r4c1:
            if st.button("1", key="sci_1", use_container_width=True):
                append_digit(1)
                st.rerun()
        with r4c2:
            if st.button("2", key="sci_2", use_container_width=True):
                append_digit(2)
                st.rerun()
        with r4c3:
            if st.button("3", key="sci_3", use_container_width=True):
                append_digit(3)
                st.rerun()
        with r4c4:
            if st.button("+", key="sci_add", use_container_width=True, help="Addition"):
                set_binary_operator("+")
                st.rerun()

        # Integrated Keypad Row 5: ± | 0 | . | =
        r5c1, r5c2, r5c3, r5c4 = st.columns(4)
        with r5c1:
            if st.button("±", key="sci_sign", use_container_width=True, help="Toggle positive/negative"):
                toggle_sign()
                st.rerun()
        with r5c2:
            if st.button("0", key="sci_0", use_container_width=True):
                append_digit(0)
                st.rerun()
        with r5c3:
            if st.button(".", key="sci_dot", use_container_width=True, help="Decimal point"):
                append_decimal()
                st.rerun()
        with r5c4:
            if st.button("=", key="sci_eq", type="primary", use_container_width=True, help="Calculate result"):
                calculate_equals()
                st.rerun()


# 3. PERCENTAGE MODE (Display ONLY the percentage calculator)
elif st.session_state["calc_mode"] == "Percentage":
    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        st.subheader("Percentage Calculator", anchor=False)
        st.caption("Calculate percentages of values, ratio percentages, and percentage increase or decrease.")

        pct_type = st.selectbox(
            "Select Calculation Type",
            [
                "1. Percentage of a number (What is X% of Y?)",
                "2. Percentage increase or decrease (Change from X to Y)",
                "3. Ratio percentage (X is what % of Y?)",
            ],
            key="pct_calc_type",
        )

        with st.container(border=True):
            if pct_type.startswith("1."):
                st.markdown("**Formula**: `Result = (X × Y) / 100`")
                st.caption("Calculates the exact portion representing X percent of a base number Y.")

                col_x, col_y = st.columns(2)
                with col_x:
                    val_x = st.number_input("Percentage (X %)", value=15.0, step=1.0)
                with col_y:
                    val_y = st.number_input("Base Value (Y)", value=200.0, step=10.0)

                calc_res = (val_x * val_y) / 100
                st.metric(label="Result", value=format_num(calc_res))

                if st.button("Send Result to Calculator", icon=":material/check:", use_container_width=True):
                    res_str = format_num(calc_res)
                    add_history_entry(f"{val_x}% of {val_y}", res_str)
                    load_value_into_calculator(res_str)
                    st.rerun()

            elif pct_type.startswith("2."):
                st.markdown("**Formula**: `Change (%) = ((Y − X) / |X|) × 100%`")
                st.caption("Calculates the relative percentage growth or decrease from original X to new Y.")

                col_x, col_y = st.columns(2)
                with col_x:
                    orig_x = st.number_input("Original Value (X)", value=100.0, step=10.0)
                with col_y:
                    final_y = st.number_input("New Value (Y)", value=125.0, step=10.0)

                if orig_x == 0:
                    st.warning("Original Value (X) cannot be zero to calculate percentage change.", icon=":material/warning:")
                else:
                    change_pct = ((final_y - orig_x) / abs(orig_x)) * 100
                    trend = "Increase" if change_pct >= 0 else "Decrease"
                    delta_str = f"+{format_num(change_pct)}%" if change_pct > 0 else f"{format_num(change_pct)}%"

                    st.metric(label=f"Percentage {trend}", value=delta_str)

                    if st.button("Send Result to Calculator", icon=":material/check:", use_container_width=True):
                        res_str = format_num(change_pct)
                        add_history_entry(f"Change from {orig_x} to {final_y}", f"{res_str}%")
                        load_value_into_calculator(res_str)
                        st.rerun()

            elif pct_type.startswith("3."):
                st.markdown("**Formula**: `Percentage (%) = (X / Y) × 100%`")
                st.caption("Calculates what proportion part X represents out of total Y.")

                col_x, col_y = st.columns(2)
                with col_x:
                    part_x = st.number_input("Part Value (X)", value=50.0, step=5.0)
                with col_y:
                    total_y = st.number_input("Total Value (Y)", value=250.0, step=10.0)

                if total_y == 0:
                    st.warning("Total Value (Y) cannot be zero for percentage ratio calculation.", icon=":material/warning:")
                else:
                    ratio_res = (part_x / total_y) * 100
                    st.metric(label="Percentage Ratio", value=f"{format_num(ratio_res)}%")

                    if st.button("Send Result to Calculator", icon=":material/check:", use_container_width=True):
                        res_str = format_num(ratio_res)
                        add_history_entry(f"({part_x} / {total_y}) × 100%", f"{res_str}%")
                        load_value_into_calculator(res_str)
                        st.rerun()


# 4. CALCULATION HISTORY (Display history ONLY when explicitly selected)
elif st.session_state["calc_mode"] == "Calculation History":
    _, center_col, _ = st.columns([1, 2, 1])

    with center_col:
        hist_h1, hist_h2 = st.columns([3, 1], vertical_alignment="center")
        with hist_h1:
            st.subheader("Calculation History", anchor=False)
        with hist_h2:
            if st.button(
                "Clear History",
                icon=":material/delete:",
                use_container_width=True,
                disabled=len(st.session_state["history"]) == 0,
                help="Clear all stored calculation records",
            ):
                clear_history()
                st.rerun()

        if len(st.session_state["history"]) == 0:
            st.info("No calculations performed yet in this session.", icon=":material/info:")
        else:
            for idx, entry in enumerate(st.session_state["history"]):
                with st.container(border=True):
                    c_txt, c_action = st.columns([3, 1], vertical_alignment="center")
                    with c_txt:
                        st.caption(f":material/schedule: {entry['time']}")
                        st.markdown(f"**{entry['expression']}**")
                        st.metric(
                            label="Result",
                            value=f"= {entry['result']}",
                            label_visibility="collapsed",
                        )
                    with c_action:
                        if st.button(
                            "Reuse",
                            key=f"hist_reuse_{idx}",
                            icon=":material/replay:",
                            use_container_width=True,
                            help="Load this result into the calculator display",
                        ):
                            load_value_into_calculator(entry["result"])
                            st.rerun()

        st.caption(":material/info: History is saved for your current session and persists during mode switches.")

# Footer info
st.divider()
st.caption(
    ":material/info: SmartCalc | Built with native Streamlit widgets | Session State Persisted",
    text_alignment="center",
)
